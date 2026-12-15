import os
import re
import base64

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
SD = os.path.join(RAW1, "Scripts")
TXT = os.path.join(RAW1, "Game", "Text", "zh-CN")

lines = []

# 1) Megaera 前置条件块（找 BecameCloseWithMegaera01 之前的 GameStateRequirements）
p = os.path.join(SD, "DeathLoopData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alllines = src.split("\n")

lines.append("=== Megaera 事件的前置条件（L3180-3245）===")
for i in range(3179, min(3246, len(alllines))):
    lines.append(f"  {i+1}: {alllines[i]}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
