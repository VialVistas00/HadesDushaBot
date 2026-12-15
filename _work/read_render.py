import os
import base64

KB = r"D:\hades-kb"
p = os.path.join(KB, "tools", "gen_recipes.py")
src = open(p, encoding="utf-8", errors="ignore").read().split("\n")

lines = []
lines.append("=== L318-360（render_list + flatten）===")
for i in range(317, min(361, len(src))):
    lines.append(f"  {i+1}: {src[i].rstrip()}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
