import os
import re
import json
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT2 = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")
LIB = os.path.join(KB, "index", "recipe_lib.json")

lines = []

# 1) 列出所有裸 ID 标题，按前缀归类
lib = json.loads(open(LIB, encoding="utf-8").read())
bare = {}
for g in lib:
    for rid, r in lib[g].items():
        t = (r.get("title") or "").strip()
        if re.fullmatch(r"[A-Za-z0-9_]+", t):
            bare.setdefault(g, []).append((rid, t, r.get("kind")))

for g in bare:
    lines.append(f"=== {g} 裸 ID {len(bare[g])} 条 ===")
    # 按前缀分组
    from collections import Counter
    pref = Counter()
    for rid, t, k in bare[g]:
        pref[k] += 1
    for k, n in pref.most_common():
        lines.append(f"  {k}: {n}")
lines.append("")

# 2) 看 WeaponShopData.lua 的结构，找 DisplayName
p = os.path.join(SD2, "WeaponShopData.lua")
if os.path.isfile(p):
    src = open(p, encoding="utf-8", errors="ignore").read()
    for target in ("BaseStaffAspect2", "StaffClearCastAspect2"):
        m = re.search(r'Name\s*=\s*"' + target + r'"', src)
        if m:
            s = max(0, m.start() - 600)
            lines.append(f"=== WeaponShopData.lua 里 {target} 附近 ===")
            lines.append(src[s:m.start() + 500])
            lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
