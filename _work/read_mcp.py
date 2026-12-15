import os
import re
import base64

KB = r"D:\hades-kb"
p = os.path.join(KB, "tools", "hades_kb_mcp.py")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")

lines = []
lines.append(f"=== hades_kb_mcp.py 共 {len(alll)} 行 ===")

lines.append("")
lines.append("=== 工具定义（@tool 或 def）===")
for i, l in enumerate(alll):
    if re.search(r'^(async )?def |^@|TOOLS\s*=|name\s*=\s*"hades_', l):
        lines.append(f"  L{i+1}: {l.strip()[:120]}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
