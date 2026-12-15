import os
import json
import re
import base64

KB = r"D:\hades-kb"
lines = []

# 1) 从 raw 里把所有形态的 TraitName 与其在 Recipe 库中的收录情况对照
p = os.path.join(KB, "index", "recipe_lib.json")
lib = json.loads(open(p, encoding="utf-8").read())

h1 = lib.get("hades1", {})
h2 = lib.get("hades2", {})

lines.append(f"=== 配方库规模 ===")
lines.append(f"  hades1: {len(h1)} 条")
lines.append(f"  hades2: {len(h2)} 条")

# 2) 所有 hades1 武器形态
lines.append("")
lines.append("=== hades1 武器形态条目 ===")
ASPECTS = ["SwordConsecrationTrait", "SpearSpinTravel", "GunLoadedGrenadeTrait",
           "BowBondTrait", "ShieldLoadAmmoTrait", "FistDetonateTrait"]
for a in ASPECTS:
    r = h1.get(a)
    if r:
        lines.append(f"  [OK] {a}   title={r.get('title')}  weapon={r.get('weapon')}")
    else:
        lines.append(f"  [MISS] {a}")

# 3) hades2 武器形态
lines.append("")
lines.append("=== hades2 含 Aspect 的条目 ===")
cnt = 0
for k, v in h2.items():
    if "Aspect" in k or "aspect" in str(v.get("kind","")):
        cnt += 1
        if cnt <= 25:
            lines.append(f"  {k}  title={v.get('title')}  kind={v.get('kind')}")
lines.append(f"  合计 {cnt} 条")

# 4) 收录了哪些 kind
lines.append("")
lines.append("=== hades1 kind 分布 ===")
from collections import Counter
c1 = Counter(v.get("kind") for v in h1.values())
for k, n in c1.most_common():
    lines.append(f"  {k}: {n}")

lines.append("")
lines.append("=== hades2 kind 分布 ===")
c2 = Counter(v.get("kind") for v in h2.values())
for k, n in c2.most_common():
    lines.append(f"  {k}: {n}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
