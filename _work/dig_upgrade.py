import os
import re
import base64

KB = r"D:\hades-kb"
SD = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

# 1) WorldUpgradeAltRunDoor 定义
for fn in ("WorldUpgradeData.lua",):
    p = os.path.join(SD, fn)
    if not os.path.isfile(p):
        continue
    src = open(p, encoding="utf-8", errors="ignore").read()
    i = src.find("WorldUpgradeAltRunDoor")
    if i >= 0:
        start = src.rfind("\n\t", 0, i)
        lines.append(f"=== {fn} WorldUpgradeAltRunDoor 定义 ===")
        lines.append(src[max(0, start): i + 1400])
        lines.append("")

# 2) 中文文本
p = os.path.join(TXT, "HelpText.zh-CN.sjson")
txt = open(p, encoding="utf-8", errors="ignore").read()
alll = txt.split("\n")
lines.append("=== HelpText 里 WorldUpgradeAltRunDoor ===")
for i, l in enumerate(alll):
    if "WorldUpgradeAltRunDoor" in l:
        s = max(0, i - 3)
        for j in range(s, min(i + 8, len(alll))):
            lines.append(f"  L{j+1}: {alll[j].rstrip()[:150]}")
        lines.append("")

# 3) StormStop 定义
p2 = os.path.join(SD, "WorldUpgradeData.lua")
src2 = open(p2, encoding="utf-8", errors="ignore").read()
i2 = src2.find("WorldUpgradeStormStop")
if i2 >= 0:
    start = src2.rfind("\n\t", 0, i2)
    lines.append("=== WorldUpgradeStormStop 定义 ===")
    lines.append(src2[max(0, start): i2 + 1200])

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
