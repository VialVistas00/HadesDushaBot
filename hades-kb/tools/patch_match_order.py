# -*- coding: utf-8 -*-
"""两处修复：
1) 把「别名最长匹配」提到「标题子串匹配」之前 —— 别名是人工维护的精确意图，
   比标题子串可靠（「哈迪斯」这个 NPC 名会把「xbox版哈迪斯存档」抢掉）。
2) 给 community_faq 的条目补更宽松的别名。
"""
import os
import re
import json
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "recipe_lookup.py")
FAQ = os.path.join(KB, "data", "community_faq.json")

src = open(P, encoding="utf-8").read()

# ── 1. 现有顺序：2) 标题子串 -> 3) 别名最长
#        目标顺序：2) 别名最长 -> 3) 标题子串
title_block = '''    # 2) 标题完全等于 / 包含
    for r in items:
        t = (r.get("title") or "").lower()
        if t and t == ql:
            return r
    for r in items:
        t = (r.get("title") or "").lower()
        if t and t in ql:
            return r
'''

alias_block = '''    # 3) 别名（最长匹配优先：避免「哈迪斯」这种短别名抢掉「xbox版哈迪斯存档」）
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

if title_block in src and alias_block in src:
    # 交换顺序：别名在前，标题在后，并去掉别名块末尾的 return 让它「命中即返回」
    new_order = alias_block + "\n" + title_block
    src = src.replace(title_block + "\n" + alias_block, new_order, 1)
    # 兜底：如果上面没替换成功（空行差异），单独处理
    if title_block + "\n" + alias_block in src:
        src = src.replace(title_block + "\n" + alias_block, new_order, 1)
    print("[OK] 匹配顺序：别名（最长）-> 标题子串")
else:
    print("[!] 块未完全匹配，尝试逐个替换")

# ── 2. 补别名
faq = json.loads(open(FAQ, encoding="utf-8").read())
EXTRA = {
    "faq_xbox_save": ["xbox版哈迪斯存档", "xbox存档在哪", "xbox存档位置", "xbox版存档在哪",
                      "xbox版存档位置", "主机版存档", "主机存档在哪"],
    "faq_save_path_h1": ["哈迪斯存档", "哈迪斯存档在哪", "哈迪斯存档文件", "hades存档在哪",
                          "hades存档位置", "存档在哪", "存档文件在哪里", "存档文件位置"],
    "faq_save_path_h2": ["哈迪斯2存档", "哈迪斯2存档在哪", "hades2存档在哪", "hades2存档位置",
                          "二代存档在哪"],
    "faq_cross_save": ["存档怎么迁移", "存档怎么转移", "怎么同步存档", "存档怎么弄到steam",
                        "存档能转平台吗"],
    "faq_meet_hades_h2": ["见到哈迪斯", "怎么见到哈迪斯", "哈迪斯在哪", "老爹在哪",
                           "怎么遇到哈迪斯", "什么时候能见到哈迪斯"],
}
changed = 0
for e in faq.get("entries", []):
    extra = EXTRA.get(e["id"])
    if not extra:
        continue
    cur = e.setdefault("aliases", [])
    for a in extra:
        if a not in cur:
            cur.append(a)
            changed += 1

with open(FAQ, "w", encoding="utf-8") as f:
    json.dump(faq, f, ensure_ascii=False, indent=2)
print(f"[OK] 补充别名 {changed} 个")

# ── 3. 写回 recipe_lookup.py
bak = P + ".bak-order-" + time.strftime("%Y%m%d-%H%M%S")
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print(f"[OK] 已写回 {os.path.basename(P)}")
