import os
import json
import base64

KB = r"D:\hades-kb"
lines = []

# 1) 先看现有 recipe_lookup.py 里的 HINTS 和 WEAPON_HINTS
p = os.path.join(KB, "tools", "recipe_lookup.py")
txt = open(p, encoding="utf-8", errors="ignore").read()
lines.append("=== recipe_lookup.py 里的 HINTS 段 ===")
i = txt.find("HINTS")
if i >= 0:
    lines.append(txt[i:i+2500])
else:
    lines.append("(未找到 HINTS)")

lines.append("")
lines.append("=== WEAPON_HINTS 段 ===")
j = txt.find("WEAPON_HINTS")
if j >= 0:
    lines.append(txt[j:j+1500])

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
