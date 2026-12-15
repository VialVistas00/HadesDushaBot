import os
import re
import json
import base64

KB = r"D:\hades-kb"
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
DLG = os.path.join(KB, "index", "dialogs.json")
d = json.loads(open(DLG, encoding="utf-8").read())

lines = []

# 1) 在对话库里找含 GuanYu / Gilgamesh 的 Event
lines.append("=== 对话库里含 GuanYu 的 Event ===")
for ev in sorted(d):
    if "GuanYu" in ev:
        lines.append(f"  {ev}  ({len(d[ev])} 条)")

lines.append("")
lines.append("=== 含 Gilgamesh 的 Event ===")
for ev in sorted(d):
    if "Gilgamesh" in ev:
        lines.append(f"  {ev}  ({len(d[ev])} 条)")

# 2) 在原始 sjson 里搜 AchillesRevealsGuanYuAspect01
lines.append("")
lines.append("=== 原始 sjson 里的 AchillesRevealsGuanYu ===")
p = os.path.join(TXT1, "_NPCData.zh-CN.sjson")
c = open(p, encoding="utf-8", errors="ignore").read()
for m in re.finditer(r'Event:\s*(\w*GuanYu\w*)', c):
    lines.append(f"  Event: {m.group(1)}")

lines.append("")
lines.append("=== 原始 sjson 里的 Gilgamesh Aspect ===")
for m in re.finditer(r'Event:\s*(\w*Gilgamesh\w*)', c):
    lines.append(f"  Event: {m.group(1)}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
