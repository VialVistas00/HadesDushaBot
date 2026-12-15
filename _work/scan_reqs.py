import os
import re
import json
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
LIB = os.path.join(KB, "index", "recipe_lib.json")

lines = []

# 找出两作里所有 "NamedRequirements" 被引用的名字（这些是成体系的条件组）
names = {}
for tag, sd in (("h1", SD1), ("h2", SD2)):
    if not os.path.isdir(sd):
        continue
    for fn in sorted(os.listdir(sd)):
        if not fn.endswith(".lua"):
            continue
        p = os.path.join(sd, fn)
        try:
            c = open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for m in re.finditer(r'NamedRequirements(?:False)?\s*=\s*\{([^}]*)\}', c):
            for nm in re.findall(r'"([A-Za-z0-9_]+)"', m.group(1)):
                names.setdefault(nm, set()).add(f"{tag}:{fn}")

lines.append(f"=== NamedRequirements 组共 {len(names)} 个 ===")
# 只列被引用 >=2 次的（成体系的条件组）
hot = [(k, v) for k, v in names.items() if len(v) >= 2]
hot.sort(key=lambda x: -len(x[1]))
for k, v in hot[:40]:
    lines.append(f"  {k}  ({len(v)} 处)")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
