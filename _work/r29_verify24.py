# -*- coding: utf-8 -*-
"""24 个武器形态全量核对：源码数组顺序 + 官方中文名 vs 库内对照表。"""
import os, io, sys, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
WU = os.path.join(H1, 'Scripts', 'WeaponUpgradeData.lua')
ZH = os.path.join(H1, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson')

wu = open(WU, encoding='utf-8', errors='replace').read()
zh = open(ZH, encoding='utf-8', errors='replace').read()

# 1) 按武器块切分
WEAPONS = ['SwordWeapon', 'SpearWeapon', 'ShieldWeapon', 'BowWeapon', 'FistWeapon', 'GunWeapon']
CN = {'SwordWeapon': '剑', 'SpearWeapon': '矛', 'ShieldWeapon': '盾',
      'BowWeapon': '弓', 'FistWeapon': '拳', 'GunWeapon': '炮'}

blocks = {}
for w in WEAPONS:
    m = re.search(r'\n\t' + w + r'\s*=\s*\n\t\{(.*?)\n\t\},', wu, re.S)
    if not m:
        print('!! 找不到块', w)
        continue
    blocks[w] = m.group(1)

def display_name(trait):
    m = re.search(r'Id = "' + re.escape(trait) + r'"\s*\n\s+DisplayName = "([^"]*)"', zh)
    return m.group(1) if m else '(无中文名)'

order = []
for w in WEAPONS:
    body = blocks.get(w, '')
    # 每一项：找 TraitName 或 RequiredInvestmentTraitName
    items = re.split(r'\n\t\t\},?\s*\n\t\t\{', body)
    idx = 0
    for chunk in items:
        idx += 1
        t = re.search(r'\n\s+TraitName = "(\w+)"', chunk)
        ti = re.search(r'RequiredInvestmentTraitName = "(\w+)"', chunk)
        name = (t.group(1) if t else (ti.group(1) if ti else None))
        order.append((w, idx, name))

print('=== 源码数组顺序 ===')
for w, i, n in order:
    print(f'{CN[w]}{i}  {n}  ->  {display_name(n) if n else "(none)"}')

# 2) 库内对照表
lib = json.loads(open(r'D:\hades-kb\index\recipe_lib.json', encoding='utf-8').read())
row = lib['hades1'].get('aspect_map_all') or {}
ans = row.get('answer') or ''
print()
print('=== 与库内对照表比对 ===')
mismatch = 0
for w, i, n in order:
    if not n:
        continue
    cn = display_name(n)
    key = f'{CN[w]}{i} = '
    # 找库内该行
    line = None
    for ln in ans.split('\n'):
        if ln.strip().startswith(key.strip()) or ln.strip().startswith(f'{CN[w]}{i}='):
            line = ln.strip()
            break
    status = 'OK'
    if line is None:
        status = 'MISSING_IN_TABLE'
        mismatch += 1
    else:
        if cn not in line:
            status = f'MISMATCH (表里写 {line})'
            mismatch += 1
    print(f'[{status}] {key}{cn}   (源码 {n})')

print()
print('差异数:', mismatch)
