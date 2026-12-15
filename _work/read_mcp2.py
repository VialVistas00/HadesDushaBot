import os
import base64

KB = r"D:\hades-kb"
p = os.path.join(KB, "tools", "hades_kb_mcp.py")
src = open(p, encoding="utf-8", errors="ignore").read().split("\n")

lines = []
lines.append("=== L140-200（tool_recipe + tool_stats + TOOLS 开头）===")
for i in range(139, min(201, len(src))):
    lines.append(f"  {i+1}: {src[i].rstrip()}")

lines.append("")
lines.append("=== L192-260（TOOLS 字典）===")
for i in range(191, min(261, len(src))):
    lines.append(f"  {i+1}: {src[i].rstrip()}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
