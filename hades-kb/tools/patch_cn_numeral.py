# -*- coding: utf-8 -*-
"""补上「盾四」这类中文数字的紧凑写法。"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "recipe_lookup.py")
src = open(P, encoding="utf-8").read()

# 原正则只匹配「数字+形态」，没匹配「中文数字」紧跟武器字的情况
old = r"""    m_compact = re.search(r'(剑|刀|矛|枪|盾|弓|拳|炮|杖|斧|火炬|衣)\s*([1-5一二三四五])\s*形态?', q)"""

new = r"""    m_compact = re.search(r'(剑|刀|矛|枪|盾|弓|拳|炮|杖|斧|火炬|衣)\s*([1-5一二三四五])(?:\s*形态)?', q)"""

if old in src:
    src = src.replace(old, new, 1)
    bak = P + ".bak-cn-" + time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(P, bak)
    open(P, "w", encoding="utf-8").write(src)
    print("[OK] 已修正中文数字匹配")
else:
    print("[!] 未找到原正则，检查是否已改")
