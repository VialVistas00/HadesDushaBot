import os
import re
import json
import base64

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

lines = []

# 1) NPCData.lua 结构：看一条对话定义
p = os.path.join(SD1, "NPCData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")
lines.append(f"=== NPCData.lua 共 {len(alll)} 行 ===")

# 找 NyxRevealsArthurAspect01 的定义
for t in ("NyxRevealsArthurAspect01", "AchillesRevealsGuanYuAspect01"):
    m = re.search(r'^\t' + t + r'\s*=\s*$', src, re.M)
    if m:
        s = src[:m.start()].count("\n")
        lines.append(f"=== {t} 定义 (L{s+1}) ===")
        depth = 0
        for i in range(s, min(s + 40, len(alll))):
            lines.append(f"  {alll[i].rstrip()[:150]}")
            depth += alll[i].count("{") - alll[i].count("}")
            if i > s + 2 and depth <= 0:
                break
        lines.append("")

# 2) 中文台词在哪
lines.append("=== zh-CN 里 NyxRevealsArthurAspect01 的台词 ===")
p2 = os.path.join(TXT1, "_NPCData.zh-CN.sjson")
c2 = open(p2, encoding="utf-8", errors="ignore").read()
i = c2.find("NyxRevealsArthurAspect01")
if i >= 0:
    lines.append(c2[max(0, i-100): i+900])
else:
    lines.append("  (未找到)")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
