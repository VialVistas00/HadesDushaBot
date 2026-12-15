import os
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

p = os.path.join(SD2, "MetaUpgradeData.lua")
src = open(p, encoding="utf-8", errors="ignore").read().split("\n")
lines.append("=== MetaUpgradeData.lua L1985-2050 ===")
for i in range(1984, min(2051, len(src))):
    lines.append(f"  {i+1}: {src[i].rstrip()}")

lines.append("")
lines.append("=== 中文名（MetaUpgradeData 里的 Name 字段 -> sjson）===")
# MetaUpgradeData 里通常有 Name = "..." 指向文本 Id
for i in range(1984, min(2051, len(src))):
    if "Name" in src[i] or "Id" in src[i]:
        lines.append(f"  L{i+1}: {src[i].strip()}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
