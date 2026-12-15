# -*- coding: utf-8 -*-
"""补齐「赏金 / 试炼」类条目：从 BountyData.lua 提取 DifficultyRating / 规定武器 / 信物 / 奖励。

用法：python fill_bounties.py [--write]
"""
import os, io, sys, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KB = r'D:\hades-kb'
RAW2 = os.path.join(KB, 'raw', 'hades2')
S = os.path.join(RAW2, 'Scripts')
ZH = os.path.join(RAW2, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson')
LIB = os.path.join(KB, 'index', 'recipe_lib.json')
OUT = os.path.join(KB, 'data', 'fill30_bounties.json')
WRITE = '--write' in sys.argv

TEXT = open(ZH, encoding='utf-8', errors='replace').read()

ZH_FILES = ['HelpText.zh-CN.sjson', 'ScreenText.zh-CN.sjson', 'TraitText.zh-CN.sjson',
            'MacroText.zh-CN.sjson', 'MiscText.zh-CN.sjson']
_IDX = None


def build_index():
    idx = {}
    for fn in ZH_FILES:
        p = os.path.join(RAW2, 'Game', 'Text', 'zh-CN', fn)
        if not os.path.isfile(p):
            continue
        t = open(p, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'Id = "(\w+)"[^}]{0,160}?DisplayName = "([^"]*)"', t):
            k, v = m.group(1), m.group(2).strip()
            if v and (k not in idx or len(v) < len(idx[k])):
                idx[k] = v
    return idx


def disp(key):
    global _IDX
    if _IDX is None:
        _IDX = build_index()
    return _IDX.get(key)


def split_blocks(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    lines = text.split('\n')
    starts = [(i, m.group(1)) for i, l in enumerate(lines)
              for m in [re.match(r'^\t(\w+)\s*=\s*$', l)] if m]
    out = []
    for idx, (i, name) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else len(lines)
        out.append((name, i + 1, '\n'.join(lines[i:end])))
    return out


def grab(block, key, kind='int'):
    if kind == 'int':
        m = re.search(r'\n\s+' + key + r'\s*=\s*(\d+)', block)
        return m.group(1) if m else None
    m = re.search(r'\n\s+' + key + r'\s*=\s*"(\w+)"', block)
    return m.group(1) if m else None


lib = json.loads(open(LIB, encoding='utf-8').read())
NK = {"武器/形态商店", "虚空之镜升级", "资源", "赏金", "世界升级"}

gaps = {}
for g in lib:
    for rid, r in lib[g].items():
        if r.get('kind') not in NK:
            continue
        flat = r.get('flat')
        body = " ".join([
            r.get('description') or "",
            (" ".join(str(x) for x in flat) if isinstance(flat, list) else (str(flat) if flat else "")),
            " ".join((s.get('text') or '') for s in (r.get('steps') or []) if isinstance(s, dict)),
        ])
        if not body.strip() or not re.search(r'\d', body):
            gaps[rid] = (g, r)

bounties = {k: v for k, v in gaps.items() if v[1].get('kind') == '赏金'}
print(f'赏金类缺口 {len(bounties)} 条')

# 形态 id -> 中文 title（从库里取）
aspect_cn = {}
for g in lib:
    for rid, r in lib[g].items():
        if 'Aspect' in rid:
            aspect_cn[rid] = r.get('title') or ''

blocks = split_blocks(os.path.join(S, 'BountyData.lua'))
entries = []
for name, line, block in blocks:
    if name not in bounties:
        continue
    g, r = bounties[name]
    diff = grab(block, 'DifficultyRating')
    kit = grab(block, 'WeaponKitName', 'str')
    upg = grab(block, 'WeaponUpgradeName', 'str')
    keep = grab(block, 'KeepsakeName', 'str')
    loot = re.findall(r'LootName = "(\w+)"', block)
    traits = re.findall(r'ItemName = "(\w+)"(?:,\s*Rarity = "(\w+)")?', block)
    maxgods = grab(block, 'MaxGodsPerRun')
    remove_fam = 'RemoveFamiliar = true' in block

    bits = []
    flat = []
    if diff:
        bits.append(f'难度评级 {diff}')
        flat.append(f'▸ 难度评级（DifficultyRating）：{diff}')
    if kit:
        kcn = disp(kit) or disp(kit + '_Full') or kit
        acn = aspect_cn.get(upg, '') if upg else ''
        if acn:
            acn = re.sub(r'（.*', '', acn)
        bits.append(f'规定武器 {kcn}' + (f'（形态 {acn}）' if acn else ''))
        flat.append(f'▸ 规定武器：{kcn}' + (f'，形态 {acn}（{upg}）' if acn else ''))
    if keep:
        kcn2 = disp(keep) or keep
        flat.append(f'▸ 规定信物：{kcn2}（{keep}）')
    if loot:
        names = [disp(x) or x for x in loot]
        flat.append(f'▸ 奖励来源：' + '、'.join(names))
    if traits:
        ts = []
        for item, rar in traits[:6]:
            nm = disp(item) or item
            ts.append(f'{nm}（{rar}）' if rar else nm)
        flat.append(f'▸ 固定奖励项：' + '、'.join(ts))
    if maxgods:
        flat.append(f'▸ 限制：本局最多 {maxgods} 位神祇（MaxGodsPerRun = {maxgods}）')
    if remove_fam:
        flat.append('▸ 限制：禁用魔宠（RemoveFamiliar = true）')

    cn = disp(name) or (disp(name + '_Short') or r.get('title') or name)
    desc = f'试炼「{cn}」（{name}）' + ('，' + '；'.join(bits) if bits else '') + '。' \
        + ('规定条件与奖励见下方分项；' if flat else '') + f'定义在 BountyData.lua:{line}。'
    entries.append({
        'id': name,
        'title': r.get('title') or cn,
        'kind': r.get('kind'),
        'game': g,
        'aliases': (r.get('aliases') or [])[:20],
        'description': desc,
        'flat': flat,
        'sources': [f'Scripts/BountyData.lua: {line}-{line + block.count(chr(10))}（{name} 定义）'],
        'tier': r.get('tier') or '',
    })

print(f'生成 {len(entries)} 条')
for e in entries[:3]:
    print()
    print(json.dumps(e, ensure_ascii=False, indent=2))
rest = [k for k in bounties if k not in {e['id'] for e in entries}]
print('\n未匹配到块:', rest)

if WRITE:
    json.dump({'entries': entries}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('[WRITE]', OUT)
else:
    print('（干跑）')
