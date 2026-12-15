import os
import re
import base64

KB = r"D:\hades-kb"
SD = os.path.join(KB, "raw", "hades2", "Scripts")
p = os.path.join(SD, "RequirementsData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alllines = src.split("\n")

lines = []
lines.append(f"=== RequirementsData.lua 总行数 {len(alllines)} ===")
lines.append("")

# 找 SurfaceRoute 相关定义
lines.append("=== SurfaceRoute 相关 ===")
for i, l in enumerate(alllines, 1):
    if "SurfaceRoute" in l:
        lines.append(f"  L{i}: {l.rstrip()[:170]}")

lines.append("")
lines.append("=== BiomeP 相关 ===")
for i, l in enumerate(alllines, 1):
    if "BiomeP" in l:
        lines.append(f"  L{i}: {l.rstrip()[:170]}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
