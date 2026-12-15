# -*- coding: utf-8 -*-
"""
生成训练数据（SFT 格式）。

来源与可靠性：
  ① trait 数值  —— 直接从 Lua 源码抽字段（和评估集 L2 同源，但**题目不重叠**）
  ② 解锁条件   —— recipe_lib 的人工条件链
  ③ 文本条目   —— 游戏内官方文案（DisplayName + Description）

关键：**答案先有，再编问题**。不是让模型编答案，是把源码里的事实包成问答对。

输出：train_sft.jsonl  （每行 {"messages": [...]} ）
"""
import json, os, random, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\hades-kb'
if not os.path.isdir(os.path.join(KB, 'index')):
    # 本地跑：脚本在 <项目>/_work/ 下，知识库在 <项目>/hades-kb/
    KB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hades-kb')
print('KB =', KB)
OUT = os.path.join(KB, 'train')
os.makedirs(OUT, exist_ok=True)
random.seed(2026)

sys.path.insert(0, os.path.join(KB, 'tools'))
import mine

TAG = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')

# ── 杜莎口吻的回答模板 ──────────────────────────────────────────
# 多套轮换，避免训出千篇一律的句式
NUM_TPL = [
    "呃……殿下问的是{cname}吧？我翻着了。\n{body}\n（出处：{src}）",
    "我查了账册，{cname}是这样的：\n{body}\n（出处：{src}）",
    "{cname}啊，这个我记着。\n{body}\n（出处：{src}）",
    "唔……{cname}的数目是这个：\n{body}\n（出处：{src}）",
]
UNLOCK_TPL = [
    "殿下想问{cname}怎么弄到手吧？我这就翻。\n{body}\n（出处：{src}）",
    "{cname}的解锁条件我抄下来了：\n{body}\n（出处：{src}）",
    "这个得一步步来，殿下。\n{body}\n（出处：{src}）",
]
TEXT_TPL = [
    "呃……{cname}，我翻到原文了：\n{body}\n（出处：{src}）",
    "{cname}的说明是这样的：\n{body}\n（出处：{src}）",
]

Q_NUM = ['{c}提升多少', '{c}的加成是多少', '{c}效果有多强', '{c}加多少',
         '{c}到底加多少啊', '{c}是啥数值', '问下{c}多少', '{c}的数值']
Q_COST = ['{c}要多少冥币', '{c}的价格', '{c}买要多少钱', '{c}多少钱']
Q_DUR = ['{c}持续多久', '{c}的持续时间', '{c}能撑多久']
Q_CD = ['{c}冷却多久', '{c}的冷却时间']
Q_DMG = ['{c}造成多少伤害', '{c}的伤害数值', '{c}伤害多少']
Q_UNLOCK = ['{c}怎么解锁', '{c}怎么获得', '{c}需要什么条件', '{c}怎么才能拿到',
            '{c}咋解锁', '{c}怎么弄到', '{c}的解锁条件']
Q_TEXT = ['{c}是什么', '{c}有什么用', '{c}的效果', '介绍一下{c}', '{c}是啥']


def pick_q(cname, field):
    if field == 'Cost':
        pool = Q_COST
    elif field == 'Duration':
        pool = Q_DUR
    elif field == 'Cooldown':
        pool = Q_CD
    elif field in ('Damage', 'BaseDamage'):
        pool = Q_DMG
    else:
        pool = Q_NUM
    return random.choice(pool).replace('{c}', cname)


def clean_cname(cn):
    """中文名去重：游戏文本里会出现「闪避 闪避  闪避」这种重复片段。"""
    cn = re.sub(r'\s{2,}', ' ', cn).strip()
    parts = cn.split(' ')
    if len(parts) > 1:
        seen, keep = set(), []
        for p in parts:
            if p and p not in seen:
                seen.add(p)
                keep.append(p)
        cn = ' '.join(keep)
    return cn.strip()


def clean_game_text(s):
    """清掉游戏富文本残留。\\Column 380 是排版占位符，不清掉会原样训进模型。"""
    s = s.replace('\\Column 380', ' ')
    s = s.replace('\\Column', ' ')
    s = s.replace('\\n', ' ')
    s = s.replace('\\', ' ')
    s = re.sub(r'\{[^}]*\}', '', s)
    s = re.sub(r'\s{2,}', ' ', s)
    return s.strip()


def looks_gappy(s):
    """判断描述里有没有被吃掉的成分。

    游戏文本里图标和数值是动态插入的，抽出来就变成「增长你与 的情谊」
    「必须卖出 个祝福」「如果你 秒 未受伤」。这种句子训进模型，它就会学会说半截话。
    """
    # 中文之间只要有空格，中间原本就是图标或数字
    if re.search(r'[\u4e00-\u9fff]\s+[\u4e00-\u9fff]', s):
        return True
    # 「卖出 个」「秒 未」——空格两侧是量词/单位
    if re.search(r'\s+[个秒分次点条道只张件]\s*[\u4e00-\u9fff]', s):
        return True
    if re.search(r'[\u4e00-\u9fff]\s+[个秒分次点条道只张件]', s):
        return True
    if re.search(r'(但你的|你的)\s+和', s):
        return True
    if re.search(r'[：:]\s*$', s):
        return True
    return False


# 内部字段名 → 人话
FIELD_HUMAN = {
    'RequiredTextLines': '要先听过这些对话',
    'RequiredFalseTextLines': '这些对话还没听过时',
    'FamiliarsUnlocked': '需要解锁',
    'RequiredTrait': '需要持有',
    'RequiredRooms': '限这几个房间',
    'TextLinesRecord': '需要对话记录',
    'GameStateRequirements': '需要满足',
    'RequiredSourceValue': '需要数值达到',
    'EncountersCompletedCache': '需要累计击败过',
    'RoomsEntered': '需要进过',
    'RequiredEncounters': '需要击败',
    'EncounterCompleted': '需要打通',
    'StoryEventCompleted': '需要完成剧情',
    'RequirementTextLinesReady': '需要这些对话已就绪',
    'RequiredCosmetics': '需要已购买',
    'RequiredBounty': '需要赏金',
    'WeaponKillsCache': '需要武器击杀数',
    'CompletedRuns': '需要通关次数',
    'EncountersOccurredCache': '需要遭遇过',
    'EncounterOccurred': '需要遭遇',
    'CosmeticsUnlocked': '需要已购买',
    'WeaponsUnlocked': '需要已解锁武器',
    'TraitDictionary': '需要持有',
    'CurrentRun': '',
    'Hero': '',
}


def humanize_cond(body):
    """把内部字段名换成人话。

    不能用 \\b 包裹：Python 的 \\b 基于 \\w，而中文字符也算 \\w，
    「需要RoomsEntered」的「要」和「R」之间没有词边界，加了 \\b 就永远匹配不上。
    改成长词优先的直替换。
    """
    out = body
    for k, v in sorted(FIELD_HUMAN.items(), key=lambda x: -len(x[0])):
        out = out.replace(k, v)
    out = out.replace('▸ ', '· ')
    out = re.sub(r'(需要){2,}', '需要', out)        # 「需要需要解锁」
    out = re.sub(r'\s{2,}', ' ', out).strip()
    out = re.sub(r'^[·、,，\s]+', '', out)
    # 换完还剩这些碎片，说明这条条件链没法转成人话，整条不用
    if re.search(r'(ThisRoom|False:|True:|InPartner|-?\d+\.[0-9]+\.)', out):
        return None
    if re.search(r'\b[A-Z][a-z]+[A-Z][A-Za-z]+\b', out):   # 残留驼峰字段名
        return None
    return out
    if len(out) > 320:
        out = out[:300] + '……'
    return out


# 只收真正的游戏文案。ShellText 里混着 Windows 系统提示（「我们检测到您的电脑
# 启用了粘滞键」），Debug/Credits/About 也不是给玩家看的内容，混进去就是污染。
TEXT_OK_FILES = ('HelpText', 'CodexText', '_NPCData', 'MiscText', '_LootData',
                 '_HeroData', 'ScreenText', 'TraitText', 'EnemyData_Text')


def text_file_ok(path):
    base = os.path.basename(path or '')
    return any(k in base for k in TEXT_OK_FILES) and not any(
        bad in base for bad in ('ShellText', 'Debug', 'Credits', 'About'))


def flat_val(v):
    v = v.strip()
    if v.startswith('{'):
        inner = v.strip('{}')
        pairs = re.findall(r'(\w+)\s*=\s*([^,\n\}]+)', inner)
        if pairs:
            return "，".join("%s = %s" % (k, x.strip()) for k, x in pairs)
    return v


# ── ① trait 数值 ────────────────────────────────────────────────
names = {}
for line in open(os.path.join(KB, 'index', 'entries.jsonl'), encoding='utf-8', errors='replace'):
    d = json.loads(line)
    if '/zh-CN/' not in (d.get('file') or ''):
        continue
    m = re.search(r'DisplayName:\s*([^|\\\n]+)', TAG.sub(' ', d.get('text') or ''))
    if m:
        nm = m.group(1).strip()
        if 2 <= len(nm) <= 24 and not nm.isascii():
            names.setdefault((d['game'], d['id']), nm)

print('中文名:', len(names))

rows = []
for g in ('hades1', 'hades2'):
    d = os.path.join(KB, 'raw', g, 'Scripts')
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.lua') or 'Trait' not in fn:
            continue
        text = open(os.path.join(d, fn), encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r"^\t([A-Z][A-Za-z0-9_]+)\s*=\s*$", text, re.M):
            ident = m.group(1)
            cn = names.get((g, ident))
            if not cn:
                continue
            blk, _ = mine._block_of(text, ident), None
            if not blk or len(blk) < 60:
                continue
            got = {}
            for fld in ('BaseValue', 'BaseDamage', 'Damage', 'RarityBonus', 'Cost',
                        'Cooldown', 'ChargeTime', 'Duration', 'MaxHealth'):
                mm = re.search(r"\b" + fld + r"\s*=\s*(-?\d[\d\./]*)", blk)
                if mm and mm.group(1) not in ('0', '0.0', '1', '1.0', '1.00'):
                    got[fld] = mm.group(1)
            if got:
                line = mine.exact_line(text, ident)
                rows.append({'game': g, 'id': ident, 'cn': cn, 'file': fn,
                             'line': line, 'fields': got})
print('trait 候选:', len(rows))

samples = []
for r in rows:
    for fld, val in list(r['fields'].items())[:2]:
        q = pick_q(r['cn'], fld)
        body = "%s = %s" % (fld, flat_val(val))
        a = random.choice(NUM_TPL).format(cname=r['cn'], body=body,
                                          src="%s %s:%d" % (r['game'], r['file'], r['line']))
        samples.append({'q': q, 'a': a, 'game': r['game'],
                        'src': '%s Scripts/%s:%d' % (r['game'], r['file'], r['line']),
                        'kind': 'numeric'})
print('数值类样本:', len(samples))

# ── ② 解锁条件 ──────────────────────────────────────────────────
lib = json.load(open(os.path.join(KB, 'index', 'recipe_lib.json'), encoding='utf-8'))
n_unlock = 0
for g, items in lib.items():
    for rid, r in items.items():
        body = " ".join(r.get('flat') or []) or " ".join(
            s.get('text') or '' for s in (r.get('steps') or []))
        title = (r.get('title') or '').strip()
        if len(body.strip()) < 25 or not title or title == rid or title.isascii():
            continue
        hbody = humanize_cond(body[:600])
        if not hbody:
            continue          # 条件链转不成人话，跳过
        q = random.choice(Q_UNLOCK).replace('{c}', title)
        a = random.choice(UNLOCK_TPL).format(
            cname=title, body=hbody,
            src=(r.get('sources') or ['游戏数据'])[0])
        samples.append({'q': q, 'a': a, 'game': g,
                        'src': (r.get('sources') or [''])[0], 'kind': 'unlock'})
        n_unlock += 1
print('解锁类样本:', n_unlock)

# ── ③ 文本条目（描述完整、有信息量的）────────────────────────────
n_text = 0
for line in open(os.path.join(KB, 'index', 'entries.jsonl'), encoding='utf-8', errors='replace'):
    d = json.loads(line)
    if '/zh-CN/' not in (d.get('file') or ''):
        continue
    if not text_file_ok(d.get('file')):
        continue
    txt = TAG.sub(' ', d.get('text') or '')
    txt = clean_game_text(txt)
    m = re.search(r'DisplayName:\s*([^|]+)\s*\|\s*Description:\s*(.+)', txt)
    if not m:
        continue
    cn, desc = clean_cname(m.group(1).strip()), m.group(2).strip()
    desc = re.sub(r'^[：:、\s]+', '', desc).strip()      # 原文常以「：」开头
    # 还有没被 FIELD_HUMAN 覆盖的驼峰字段名 → 这条条件链没转干净，跳过
    if re.search(r'\b[A-Z][a-z]+[A-Z][A-Za-z]+\b', desc):
        continue
    if not (2 <= len(cn) <= 24 and not cn.isascii()):
        continue
    if len(desc) < 25 or len(desc) > 240:
        continue
    if looks_gappy(desc):
        continue
    q = random.choice(Q_TEXT).replace('{c}', cn)
    a = random.choice(TEXT_TPL).format(cname=cn, body=desc,
                                       src="%s %s" % (d['game'], d.get('file')))
    samples.append({'q': q, 'a': a, 'game': d['game'],
                    'src': "%s %s :: %s" % (d['game'], d.get('file'), d.get('id')),
                    'kind': 'text'})
    n_text += 1
print('文本类样本:', n_text)

# ── 去重 + 打散 + 写盘 ─────────────────────────────────────────
seen, uni = set(), []
for s in samples:
    k = (s['q'], s['a'][:40])
    if k in seen:
        continue
    seen.add(k)
    uni.append(s)
random.shuffle(uni)

p = os.path.join(OUT, 'train_sft.jsonl')
with open(p, 'w', encoding='utf-8') as f:
    for s in uni:
        f.write(json.dumps({
            'question': s['q'],
            'answer': s['a'],
            'game': s['game'],
            'sources': [s['src']],
            'kind': s['kind'],
        }, ensure_ascii=False) + '\n')

from collections import Counter
c = Counter(s['kind'] for s in uni)
print('\n写出 %s  共 %d 条' % (p, len(uni)))
for k, v in c.most_common():
    print('  %-8s %d' % (k, v))

print('\n=== 样本 ===')
for s in uni[:5]:
    print('─' * 60)
    print('Q:', s['q'])
    print('A:', s['a'].replace('\n', ' / ')[:180])
