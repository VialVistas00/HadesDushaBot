# -*- coding: utf-8 -*-
"""别名匹配时，给「有人工完整答案」的条目加权。

问题：'畅通无阻' 同时是旧条目 WorldUpgradeAltRunDoor 的 title 和人工条目
      route_surface_unlock 的 alias，长度相同时按遍历顺序，旧的先命中。

修法：同名命中时，若一方有 answer 字段（人工写的完整答案），优先选它。
"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "recipe_lookup.py")
src = open(P, encoding="utf-8").read()

old = '''    # 3) 别名（最长匹配优先：避免「哈迪斯」这种短别名抢掉「xbox版哈迪斯存档」）
    best = None
    best_len = 0
    for r in items:
        for a in r.get("aliases") or []:
            if not a:
                continue
            if a.lower() in ql and len(a) > best_len:
                best = r
                best_len = len(a)
    if best:
        return best
'''

new = '''    # 3) 别名（最长匹配优先；长度相同时优先「有完整答案」的人工条目）
    best = None
    best_key = (-1, -1)
    for r in items:
        has_answer = 1 if r.get("answer") else 0
        for a in r.get("aliases") or []:
            if not a:
                continue
            if a.lower() in ql:
                key = (len(a), has_answer)
                if key > best_key:
                    best = r
                    best_key = key
    if best:
        return best
'''

if old in src:
    src = src.replace(old, new, 1)
    bak = P + ".bak-answer-" + time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(P, bak)
    open(P, "w", encoding="utf-8").write(src)
    print("[OK] 别名匹配已加入 answer 权重")
else:
    print("[!] 未匹配到别名段")
