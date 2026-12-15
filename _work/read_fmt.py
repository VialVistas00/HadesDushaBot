import os
import base64

KB = r"D:\hades-kb"
p = os.path.join(KB, "tools", "recipe_lookup.py")
txt = open(p, encoding="utf-8", errors="ignore").read()

lines = []
i = txt.find("def format_recipe(")
j = txt.find("\ndef ", i + 10)
lines.append("=== format_recipe（前 60 行）===")
seg = txt[i:j] if j > i else txt[i:i+4000]
for n, l in enumerate(seg.split("\n")[:62], 1):
    lines.append(f"  {n}: {l}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
