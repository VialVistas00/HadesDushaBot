# -*- coding: utf-8 -*-
"""追问那条链：AddSuperRarityBoost 加的是 SuperTemporaryBoonRarityTrait，再往下挖一层。"""
import sys
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

for ident in ('SuperTemporaryBoonRarityTrait', 'ShopTrait'):
    print('=' * 66)
    print(ident)
    for g in ('hades1',):
        blocks = mine.find_ident(ident, g)
        if not blocks:
            print(f'  [{g}] 未找到')
            continue
        fn, line, blk = blocks[0]
        print(f'  [{g}] {fn}:{line}')
        print(blk[:900])
        print('  --- 字段 ---')
        print('  ', mine.grab_fields(blk, mine.NUMERIC_FIELDS))
        print('  InheritFrom:', mine.inherit_of(blk))

# 顺便看 GetUpgradedRarity 完整映射表
print('=' * 66)
print('GetUpgradedRarity 全文')
for g in ('hades1',):
    blocks = mine.find_ident('GetUpgradedRarity', g)
    if blocks:
        fn, line, blk = blocks[0]
        print(f'[{g}] {fn}:{line}')
        print(blk)
