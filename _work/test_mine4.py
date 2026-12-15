# -*- coding: utf-8 -*-
"""连本地 8199 服务，端到端验证 mine 的多跳挖掘。"""
import os, sys
os.environ['HADES_KB_API'] = 'http://127.0.0.1:8199'
os.environ['HADES_KB_TOKEN'] = 'testtok'
sys.path.insert(0, r'D:\数据文件\项目\Hades杜莎bot\hades-kb\tools')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import importlib, mine
importlib.reload(mine)
mine.API = 'http://127.0.0.1:8199'
mine.TOKEN = 'testtok'

cases = [
    ("阿里阿德涅的纱线提升多少稀有度", "hades1"),
    ("纱线提升多少", "hades1"),
    ("盾3特攻的伤害", None),
]
for q, g in cases:
    print('=' * 72)
    r = mine.mine(q, game=g, want_save=False)
    print(mine.format_mine(r))
    print()
