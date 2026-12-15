import os
import re
import base64

KB = r"D:\hades-kb"
p = os.path.join(KB, "tools", "gen_recipes.py")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")

lines = []
lines.append(f"=== gen_recipes.py 共 {len(alll)} 行 ===")

# 找展开相关的函数
for i, l in enumerate(alll):
    if re.search(r'def (flatten|expand|walk|render|build_flat|_flat)', l):
        lines.append(f"  L{i+1}: {l.rstrip()[:130]}")

lines.append("")
lines.append("=== 找 flat 的生成位置 ===")
for i, l in enumerate(alll):
    if "flat" in l and ("append" in l or "=" in l):
        lines.append(f"  L{i+1}: {l.strip()[:130]}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
