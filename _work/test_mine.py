# -*- coding: utf-8 -*-
"""离线验证 mine.py 的源码深挖能力（HTTP 部分跳过，本地没有 8137）。"""
import sys
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import mine

# 先看候选生成
q = "阿里阿德涅的纱线提升多少稀有度"
print('问题:', q)
print('候选标识符:', mine.candidates(q, 'hades1'))
print()

# 直接探这两个关键标识符
for ident in ('TemporaryBoonRarityTrait', 'AddSuperRarityBoost', 'GetUpgradedRarity'):
    print('=' * 66)
    print('ident:', ident)
    for g in ('hades1', 'hades2'):
        blocks = mine.find_ident(ident, g)
        if not blocks:
            print(f'  [{g}] 未找到')
            continue
        fn, line, blk = blocks[0]
        print(f'  [{g}] {fn}:{line}  块 {len(blk)} 字符')
        print('    InheritFrom:', mine.inherit_of(blk))
        f = mine.grab_fields(blk, mine.NUMERIC_FIELDS)
        print('    数值字段:', {k: v[:40] for k, v in list(f.items())[:6]})
        # 打印块的前 400 字符，肉眼看内容
        print('    --- 块开头 ---')
        for l in blk.splitlines()[:12]:
            print('    ', l[:120])
