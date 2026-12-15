import os
import re
import base64

KB = r"D:\hades-kb"
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
p = os.path.join(TXT1, "_NPCData.zh-CN.sjson")
c = open(p, encoding="utf-8", errors="ignore").read()

lines = []
i = c.find("Event: AchillesRevealsGuanYuAspect01")
if i >= 0:
    # 取这一段的完整块
    end = c.find("Event:", i + 30)
    lines.append("=== AchillesRevealsGuanYuAspect01 第一块 ===")
    lines.append(c[max(0, i - 100): min(end, i + 2000)])

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
