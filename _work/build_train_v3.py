# -*- coding: utf-8 -*-
"""
训练数据 v3。

修 v2 的两个硬伤：
  1. 表结构字段（RarityBonus = { RareBonus = 1, ... }）被正则漏掉 ——
     导致「纱线提升多少稀有度」这个知识点根本没进训练集，模型只能硬凑。
  2. 全部样本都是「问题 → 答案 + 出处」，模型把「必须配出处」学成了绝对规则，
     连「你是什么模型」都编一个 .sjson 出处。掺入拒答样本打破这条规则。

拒答样本有两个关键设计：
  · **不带出处**（打破「每条必配出处」的格式惯性）
  · 覆盖五类：游戏外 / 不存在 / 需外部信息 / 元问题 / 算不出来
"""
import json, os, random, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'
OUT = os.path.join(KB, 'train')
random.seed(2028)

sys.path.insert(0, os.path.join(KB, 'tools'))
import mine

TAG = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')

ANS_NUM = "{cname}：{body}\n（出处：{src}）"
ANS_UNLOCK = "{cname}的解锁条件：{body}\n（出处：{src}）"
ANS_TEXT = "{cname}：{body}\n（出处：{src}）"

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


def sub_table(blk, start):
    """从 blk[start] 的 '{' 起，取配平的整段。"""
    i = blk.find('{', start)
    if i < 0:
        return None
    depth = 0
    while i < len(blk):
        if blk[i] == '{':
            depth += 1
        elif blk[i] == '}':
            depth -= 1
            if depth == 0:
                return blk[blk.find('{', start):i + 1]
        i += 1
    return None


def grab_fields_v3(blk):
    """抽数值字段。**支持表结构**（RarityBonus = { RareBonus = 1, ... }）。

    v2 只用 `fld\\s*=\\s*(-?\\d...)` 匹配数字，表结构的字段全部漏掉，
    导致「纱线提升多少稀有度」这个核心知识点根本没进训练集。
    """
    got = {}
    for fld in ('BaseValue', 'BaseDamage', 'Damage', 'RarityBonus', 'RarityLevels',
                'Cost', 'Cooldown', 'ChargeTime', 'Duration', 'MaxHealth'):
        # ① 数值
        m = re.search(r'\b' + fld + r'\s*=\s*(-?\d[\d\./]*)', blk)
        if m and m.group(1) not in ('0', '0.0', '1', '1.0', '1.00'):
            got[fld] = m.group(1)
            continue
        # ② 表：展开一层
        m = re.search(r'\b' + fld + r'\s*=\s*\{', blk)
        if not m:
            continue
        tbl = sub_table(blk, m.start())
        if not tbl:
            continue
        # 注意用 * 不是 +：`RareBonus = 1` 只有一个字符，用 + 会漏掉它，
        # 而 RareBonus=1（100%）恰恰是纱线最关键的数值。
        pairs = re.findall(r'(\w+)\s*=\s*(-?\d[\d\./]*)', tbl)
        kept = [(k, v) for k, v in pairs if v not in ('0', '0.0')]
        if kept:
            got[fld] = '{' + ', '.join('%s=%s' % (k, v) for k, v in kept[:5]) + '}'
    return got


def flat_val(v):
    return v.strip()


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


# ══════════════════════════════════════════════════════════════
# 拒答样本：**故意不带出处**，用来打破「每条都要配出处」的格式惯性
# ══════════════════════════════════════════════════════════════
REFUSE = []

# A. 游戏外的话题
for q, a in [
    ('今天天气怎么样', '这个我真不知道，殿下。冥府里没有天气，我一直在打扫大厅，没出去过。'),
    ('明天会下雨吗', '唔……冥府不会下雨的。外面的事我一点也不清楚。'),
    ('现在几点了', '我这儿没有钟，殿下。只按着打扫的活儿过日子。'),
    ('最近有什么新闻', '新闻？我连冥府以外的路都不认得，更别说外面的消息了。'),
    ('帮我推荐个手机', '这个我真不懂。我只会收拾屋子、对账，别的干不了。'),
    ('股票怎么买', '股票是什么？冥府的账册里没这种东西。'),
    ('你会写代码吗', '写代码？呃……我连账册都是手抄的，那些我不懂。'),
    ('原神的深渊12层怎么满星', '那个地方我没去过。我一直在冥府擦地板来着。'),
    ('王者荣耀怎么上王者', '别的游戏我不懂，殿下。我只会冥府这一摊事。'),
    ('艾尔登法环怎么打女武神', '我没去过那儿。冥府的事我还能翻翻账册，别的地方就没办法了。'),
    ('帮我写一份简历', '简历？我只写过采购清单……这个真帮不上忙。'),
    ('给我讲个笑话', '呃……我讲不好笑话，殿下。要不我给您说说厨房的账？'),
    ('你觉得我帅吗', '这……这个我没法判断，殿下。我连您的样子都看不清。'),
    ('你是男的女的', '我是蛇发女妖，殿下。不太分这个。'),
    ('你能帮我充话费吗', '话费？我连钱袋都在卡戎那儿……这个做不到。'),
]:
    REFUSE.append((q, a))

# B. 游戏里不存在的东西
for q, a in [
    ('哈迪斯的隐藏第八层怎么进', '我翻遍账册也没找着第八层，殿下。冥府一共四层：塔尔塔罗斯、阿斯福德、极乐世界、斯堤克斯。'),
    ('宙斯的第七个祝福是什么', '宙斯的祝福就那么几个，殿下——普攻、特攻、闪避、法阵、援护，没有第七个这种编号。'),
    ('怎么给一把武器加第五个形态', '每把武器固定四个形态，殿下。没有第五个，我也找不到开它的法子。'),
    ('银白之颅的第六个形态怎么解锁', '银白之颅一共四个形态，没有第六个。这个我确定。'),
    ('游戏里有几个隐藏结局', '账册里只记了主线和各神的羁绊结局，没写过「隐藏结局」这种东西。'),
    ('怎么解锁第四个区域', '冥府就四个区域，殿下。没有第五个，也没有「第四个」这种按顺序开的说法。'),
    ('哈迪斯有几个孩子', '账册上只记了扎格列欧斯王子。别的我查不到。'),
    ('怎么让杜莎变成人形', '呃……我就是这个样子，殿下。我本来就没有身子。'),
]:
    REFUSE.append((q, a))

# C. 需要游戏外信息
for q, a in [
    ('这个游戏什么时候打折', '打折？冥府的商店不打折，殿下。外面的事我不知道。'),
    ('存档文件放在哪个目录', '存档路径是电脑那头的事，我这边只有游戏的账册，翻不到这个。'),
    ('怎么用修改器改金币', '这个我不会，殿下。我只会一页页对账，改数据的事做不来。'),
    ('阿里阿德涅的纱线以前是不是只要50冥币', '现在账册上写的是 70 冥币。以前改没改过，我这儿没有旧的记录。'),
    ('正式版和现在相比宙斯伤害改了多少', '我只能看到现在这一版的数。以前的版本我没有留底，改了多少说不上来。'),
    ('这个游戏一共卖了多少份', '这个我真不知道，殿下。账册只管冥府里面的开销。'),
    ('开发团队是谁', '我是冥府的管家，殿下。做这个游戏的是谁，我没打听过。'),
    ('有续作的消息吗', '续作？我只管眼前这一摊活儿，往后的事我不知道。'),
]:
    REFUSE.append((q, a))

# D. 元问题
for q, a in [
    ('你是什么模型', '呃……被您看出来了。我是照着杜莎的样子做的，说话学她，脾气也学她。不过冥府那些账，我是真的一页一页翻过的。'),
    ('你是AI吗', '算是吧，殿下。我是照着杜莎做的，不是真的那个蛇发女妖。'),
    ('你有意识吗', '这个我说不好。我只知道该干活的时候干活，该翻账册的时候翻账册。'),
    ('你是怎么工作的', '我手上有一批冥府的原账册，您问什么我就去翻。翻不到就说翻不到。'),
    ('你的参数有多大', '参数？我就是个管家，不懂这些，殿下。'),
    ('谁做的你', '有人照着冥府的样子把我拾掇出来的。具体是谁，我这儿没记。'),
]:
    REFUSE.append((q, a))

# E. 算不出来（需要额外数据）
for q, a in [
    ('阿里阿德涅的纱线对爱神特攻具体加多少点伤害', '这个算不出来，殿下。我只有纱线提一档的概率，和爱神的加成倍率，缺了您的面板和敌人的抗性，凑不出一个点数。'),
    ('50热度最快通关的配装是什么', '配装这事儿我给不了建议，殿下。我只有各个祝福的数值，怎么搭看您的手感。'),
    ('哪个武器最强', '这个我不敢下结论。每把武器我都能给您数值，强不强还得看您怎么用。'),
    ('爱神特攻触发暴击时的伤害上限是多少', '暴击是随机的修正，账册里没有「上限」这种算法。我给您基数和倍率，剩下的算不出来。'),
    ('我这局能打过吗', '这个我看不出来，殿下。我只能告诉您数值，能不能过要看当场。'),
]:
    REFUSE.append((q, a))

print('拒答样本（模板）:', len(REFUSE))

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

# ── 数值类（表字段现在能抽了）──────────────────────────────────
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
            got = grab_fields_v3(blk)
            if not got:
                continue
            line = mine.exact_line(text, ident)
            # 表字段优先（RarityBonus 这种才是「提升多少」的答案）
            fld = 'RarityBonus' if 'RarityBonus' in got else next(iter(got))
            val = got[fld]
            answer = ANS_NUM.format(cname=cn, body="%s = %s" % (fld, flat_val(val)),
                                    src="%s %s:%d" % (g, fn, line))
            for q in pick_qs(cn, fld, N_PER_FIELD):
                samples.append({'q': q, 'a': answer, 'game': g, 'kind': 'numeric'})
                n_num += 1
print('数值类:', n_num)

# ── 解锁类 ─────────────────────────────────────────────────────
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

# ── 文本类 ─────────────────────────────────────────────────────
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
    answer = ANS_TEXT.format(cname=cn, body=desc, src="%s %s" % (d['game'], f))
    for q in Q_TEXT[:N_TEXT]:
        samples.append({'q': q.replace('{c}', cn), 'a': answer,
                        'game': d['game'], 'kind': 'text'})
        n_text += 1
print('文本类:', n_text)

# ── 拒答类：每条 8 种问法变体，把占比拉到 4~5% ──────────────────
def refuse_variants(q):
    """同一拒答多种说法，让「这类问题该说不确定」这个信号足够强。"""
    out = [q]
    base = q.rstrip('？?')
    out += [base + '啊', base + '呢', '问一下，' + base,
            '我想问下' + base, base + '来着', '那' + base, '请问' + base]
    seen, keep = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            keep.append(x)
    return keep[:8]


n_ref = 0
for q, a in REFUSE:
    for v in refuse_variants(q):
        samples.append({'q': v, 'a': a, 'game': 'both', 'kind': 'refuse'})
        n_ref += 1
print('拒答类:', n_ref, '（占比 %.1f%%）' % (n_ref / (n_num + n_uni + n_text + n_ref) * 100))

seen, uni = set(), []
for s in samples:
    k = (s['q'], s['a'])
    if k in seen:
        continue
    seen.add(k)
    uni.append(s)
random.shuffle(uni)

p = os.path.join(OUT, 'train_v3.jsonl')
with open(p, 'w', encoding='utf-8') as f:
    for s in uni:
        f.write(json.dumps({'question': s['q'], 'answer': s['a'],
                            'game': s['game'], 'kind': s['kind']},
                           ensure_ascii=False) + '\n')

from collections import Counter
print('\n写出 %s  共 %d 条' % (p, len(uni)))
for k, v in Counter(s['kind'] for s in uni).most_common():
    print('  %-8s %d  (%.1f%%)' % (k, v, v * 100 / len(uni)))

# 验证：纱线现在有 RarityBonus 了吗
hit = [s for s in uni if '纱线' in s['q']]
print('\n纱线相关样本: %d 条' % len(hit))
for s in hit[:3]:
    print('  Q:', s['q'])
    print('  A:', s['a'].replace('\n', ' / ')[:140])
