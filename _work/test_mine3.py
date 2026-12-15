# -*- coding: utf-8 -*-
"""端到端验证 mine：HTTP 部分本地不可用，但源码深挖能跑。

用那个被推脱三次的真问题当样本。
"""
import json, os, sys
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import mine

# 本地没有 8137，把 HTTP 检索短路掉，只验源码部分
mine._api = lambda path, params: None

cases = [
    ("阿里阿德涅的纱线提升多少稀有度", "hades1"),
    ("阿里阿德涅的纱线提升多少", "hades1"),
]
for q, g in cases:
    print('=' * 70)
    r = mine.mine(q, game=g, want_save=False)
    print(mine.format_mine(r))
    print()
