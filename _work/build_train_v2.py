# -*- coding: utf-8 -*-
"""
重造训练数据（v2）：同一知识点用多种问法重复出现。

v1 的教训：1003 条、每个知识点只出现 1 次，7B 模型学会了答案的**句式**，
记不住答案的**内容**——问纱线提升多少，它给出格式完美但字段/数值/出处全错的回答。

v2 的做法：同一事实喂 6~8 个不同问法，答案完全一致，逼模型建立
「问法不同 → 答案相同」的映射，而不是背句式。
"""
import json, os, random, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
OUT = os.path.join(KB, 'train')
random.seed(2027)

sys.path.insert(0, os.path.join(KB, 'tools'))
import mine

TAG = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')

# ── 答案句式：同一知识点固定用同一种开头，保证同答案 ──────────────
# 注意：同一知识点的多条样本答案必须**逐字相同**，否则模型学到的还是"每次换个说法"
ANS_NUM = "{cname}：{body}\n（出处：{src}）"
ANS_UNLOCK = "{cname}的解锁条件：{body}\n（出处：{src}）"
ANS_TEXT = "{cname}：{body}\n（出处：{src}）"

# ── 问法池：每类 8 种，同一知识点全用上 ──────────────────────────
Q_BASEVALUE = ['{c}提升多少', '{c}的加成是多少', '{c}效果有多强', '{c}加多少',
               '{c}到底加多少啊', '{c}是啥数值', '问下{c}多少', '{c}的数值是多少']
Q_COST = ['{c}要多少冥币', '{c}的价格是多少', '{c}买要多少钱', '{c}多少钱',
          '{c}卖多少冥币', '{c}的价钱', '问一下{c}的价格', '{c}多少冥币']
Q_DURATION = ['{c}持续多久', '{c}的持续时间', '{c}能撑多久', '{c}有多久',
              '{c}持续几秒', '{c}的时间长度', '{c}能持续多长时间', '问下{c}持续多久']
Q_COOLDOWN = ['{c}冷却多久', '{c}的冷却时间', '{c}冷却多长时间', '{c}多久能用一次',
              '{c}的CD', '{c}冷却几秒', '问下{c}冷却', '{c}要等多久']
Q_DAMAGE = ['{c}造成多少伤害', '{c}的伤害数值', '{c}伤害多少', '{c}打多少',
            '{c}一下多少血', '{c}的伤害是多少', '问下{c}伤害', '{c}伤害多高']
Q_UNLOCK = ['{c}怎么解锁', '{c}怎么获得', '{c}需要什么条件', '{c}怎么才能拿到',
            '{c}咋解锁', '{c}怎么弄到', '{c}的解锁条件是啥', '想拿{c}要怎么弄',
            '{c}怎么开', '{c}要满足什么才能拿']
Q_TEXT = ['{c}是什么', '{c}有什么用', '{c}的效果是什么', '介绍一下{c}',
          '{c}是啥', '{c}有什么作用', '说说{c}', '{c}怎么理解']


def pick_qs(cname, field, n):
    """按字段选问法池，取前 n 个（固定顺序，可复现）。"""
    if field == 'Cost':
        pool = Q_COST
    elif field == 'Duration':
        pool = Q_DURATION
    elif field == 'Cooldown':
        pool = Q_COOLDOWN
    elif field in ('Damage', 'BaseDamage'):
        pool = Q_DAMAGE
    else:
        pool = Q_BASEVALUE
    out = [p.replace('{c}', cname) for p in pool[:n]]
    random.shuffle(out)
    return out


def clean_cname(cn):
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
    s = s.replace('\\Column 380', ' ').replace('\\Column', ' ')
    s = s.replace('\\n', ' ').replace('\\', ' ')
    s = re.sub(r'\{[^}]*\}', '', s)
    return re.sub(r'\s{2,}', ' ', s).strip()


def looks_gappy(s):
    if re.search(r'[\u4e00-\u9fff]\s+[\u4e00-\u9fff]', s):
        return True
    if re.search(r'\s+[个秒分次点条道只张件]\s*[\u4e00-\u9fff]', s):
        return True
    if re.search(r'[\u4e00-\u9fff]\s+[个秒分次点条道只张件]', s):
        return True
    return False


def flat_val(v):
    v = v.strip()
    if v.startswith('{'):
        inner = v.strip('{}')
        pairs = re.findall(r'(\w+)\s*=\s*([^,\n\}]+)', inner)
        if pairs:
            return "，".join("%s = %s" % (k, x.strip()) for k, x in pairs)
    return v


FIELD_HUMAN = {
    'RequiredTextLines': '要先听过这些对话', 'RequiredFalseTextLines': '这些对话还没听过时',
    'FamiliarsUnlocked': '需要解锁', 'RequiredTrait': '需要持有',
    'RequiredRooms': '限这几个房间', 'TextLinesRecord': '需要对话记录',
    'GameStateRequirements': '需要满足', 'RequiredSourceValue': '需要数值达到',
    'EncountersCompletedCache': '需要累计击败过', 'RoomsEntered': '需要进过',
    'RequiredEncounters': '需要击败', 'EncounterCompleted': '需要打通',
    'StoryEventCompleted': '需要完成剧情', 'RequiredCosmetics': '需要已购买',
    'RequiredBounty': '需要赏金', 'WeaponKillsCache': '需要武器击杀数',
    'CompletedRuns': '需要通关次数', 'EncountersOccurredCache': '需要遭遇过',
    'EncounterOccurred': '需要遭遇', 'CosmeticsUnlocked': '需要已购买',
    'WeaponsUnlocked': '需要已解锁武器', 'TraitDictionary': '需要持有',
    'CurrentRun': '', 'Hero': '',
}


def humanize_cond(body):
    out = body
    for k, v in sorted(FIELD_HUMAN.items(), key=lambda x: -len(x[0])):
        out = out.replace(k, v)
    out = out.replace('▸ ', '· ')
    out = re.sub(r'(需要){2,}', '需要', out)
    out = re.sub(r'\s{2,}', ' ', out).strip()
    out = re.sub(r'^[·、,，\s]+', '', out)
    if re.search(r'(ThisRoom|False:|True:|InPartner)', out):
        return None
    if re.search(r'\b[A-Z][a-z]+[A-Z][A-Za-z]+\b', out):
        return None
    return out


# ── 中文名 ──────────────────────────────────────────────────────
names = {}
for line in open(os.path.join(KB, 'index', 'entries.jsonl'), encoding='utf-8', errors='replace'):
    d = json.loads(line)
    if '/zh-CN/' not in (d.get('file') or ''):
        continue
    m = re.search(r'DisplayName:\s*([^|\\\n]+)', TAG.sub(' ', d.get('text') or ''))
    if m:
        nm = clean_cname(m.group(1).strip())
        if 2 <= len(nm) <= 24 and not nm.isascii():
            names.setdefault((d['game'], d['id']), nm)

print('中文名:', len(names))
samples = []

# ── ① 数值类：每 trait 每字段 8 种问法 ──────────────────────────
N_PER_FIELD = 8
n_num = 0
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
            blk = mine._block_of(text, ident)
            if not blk or len(blk) < 60:
                continue
            got = {}
            for fld in ('BaseValue', 'BaseDamage', 'Damage', 'RarityBonus', 'Cost',
                        'Cooldown', 'ChargeTime', 'Duration', 'MaxHealth'):
                mm = re.search(r"\b" + fld + r"\s*=\s*(-?\d[\d\./]*)", blk)
                if mm and mm.group(1) not in ('0', '0.0', '1', '1.0', '1.00'):
                    got[fld] = mm.group(1)
            if not got:
                continue
            line = mine.exact_line(text, ident)
            fld = next(iter(got))
            val = got[fld]
            body = "%s = %s" % (fld, flat_val(val))
            answer = ANS_NUM.format(cname=cn, body=body,
                                    src="%s %s:%d" % (g, fn, line))
            for q in pick_qs(cn, fld, N_PER_FIELD):
                samples.append({'q': q, 'a': answer, 'game': g, 'kind': 'numeric'})
                n_num += 1
print('数值类:', n_num)

# ── ② 解锁类：每条 6 种问法 ────────────────────────────────────
N_UNLOCK = 6
lib = json.load(open(os.path.join(KB, 'index', 'recipe_lib.json'), encoding='utf-8'))
n_uni = 0
for g, items in lib.items():
    for rid, r in items.items():
        body = " ".join(r.get('flat') or []) or " ".join(
            s.get('text') or '' for s in (r.get('steps') or []))
        title = (r.get('title') or '').strip()
        if len(body.strip()) < 25 or not title or title == rid or title.isascii():
            continue
        hb = humanize_cond(body[:400])
        if not hb:
            continue
        answer = ANS_UNLOCK.format(cname=title, body=hb,
                                   src=(r.get('sources') or ['游戏数据'])[0])
        for q in Q_UNLOCK[:N_UNLOCK]:
            samples.append({'q': q.replace('{c}', title), 'a': answer,
                            'game': g, 'kind': 'unlock'})
            n_uni += 1
print('解锁类:', n_uni)

# ── ③ 文本类：每条约 5 种问法 ──────────────────────────────────
TEXT_OK = ('HelpText', 'CodexText', '_NPCData', 'MiscText', '_LootData',
           '_HeroData', 'ScreenText', 'TraitText')
N_TEXT = 5
n_text = 0
for line in open(os.path.join(KB, 'index', 'entries.jsonl'), encoding='utf-8', errors='replace'):
    d = json.loads(line)
    f = d.get('file') or ''
    if '/zh-CN/' not in f:
        continue
    base = os.path.basename(f)
    if not any(k in base for k in TEXT_OK) or any(b in base for b in ('ShellText', 'Debug', 'Credits', 'About')):
        continue
    txt = clean_game_text(TAG.sub(' ', d.get('text') or ''))
    m = re.search(r'DisplayName:\s*([^|]+)\s*\|\s*Description:\s*(.+)', txt)
    if not m:
        continue
    cn, desc = clean_cname(m.group(1).strip()), m.group(2).strip()
    desc = re.sub(r'^[：:、\s]+', '', desc).strip()
    if not (2 <= len(cn) <= 24 and not cn.isascii()):
        continue
    if len(desc) < 25 or len(desc) > 240 or looks_gappy(desc):
        continue
    if re.search(r'\b[A-Z][a-z]+[A-Z][A-Za-z]+\b', desc):
        continue
    answer = ANS_TEXT.format(cname=cn, body=desc,
                             src="%s %s" % (d['game'], f))
    for q in Q_TEXT[:N_TEXT]:
        samples.append({'q': q.replace('{c}', cn), 'a': answer,
                        'game': d['game'], 'kind': 'text'})
        n_text += 1
print('文本类:', n_text)

# ── 去重：同一 (问题, 答案) 只留一条 ───────────────────────────
seen, uni = set(), []
for s in samples:
    k = (s['q'], s['a'])
    if k in seen:
        continue
    seen.add(k)
    uni.append(s)
random.shuffle(uni)

p = os.path.join(OUT, 'train_v2.jsonl')
with open(p, 'w', encoding='utf-8') as f:
    for s in uni:
        f.write(json.dumps({'question': s['q'], 'answer': s['a'],
                            'game': s['game'], 'kind': s['kind']},
                           ensure_ascii=False) + '\n')

from collections import Counter
print('\n写出 %s  共 %d 条' % (p, len(uni)))
for k, v in Counter(s['kind'] for s in uni).most_common():
    print('  %-8s %d' % (k, v))

# 统计：同一答案被问了几次
ans_cnt = Counter(s['a'] for s in uni)
dist = Counter(ans_cnt.values())
print('\n每个答案的重复次数分布:')
for times, cnt in sorted(dist.items())[:10]:
    print('  %d 次: %d 个知识点' % (times, cnt))
