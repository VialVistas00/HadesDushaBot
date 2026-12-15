# -*- coding: utf-8 -*-
"""修复别名匹配优先级：短别名（如「哈迪斯」）不该抢在长别名（「xbox版哈迪斯存档」）前面。

问题：lookup() 里按 entries 顺序遍历别名，谁先命中就返回谁。
      「哈迪斯」这种 3 字别名会先撞上「xbox版哈迪斯存档在哪」。

修法：别名匹配改为「最长匹配优先」——收集所有命中的 (别名长度, 条目)，
      取长度最大的那个。
"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "recipe_lookup.py")
src = open(P, encoding="utf-8").read()

old = '''    # 3) 别名
    for r in items:
        for a in r.get("aliases") or []:
            if a and a.lower() in ql:
                return r
'''

new = '''    # 3) 别名（最长匹配优先：避免「哈迪斯」这种短别名抢掉「xbox版哈迪斯存档」）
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

if old in src:
    src = src.replace(old, new, 1)
    bak = P + ".bak-longest-" + time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(P, bak)
    open(P, "w", encoding="utf-8").write(src)
    print("[OK] 别名改为最长匹配优先")
else:
    print("[!] 未匹配到别名匹配段")
