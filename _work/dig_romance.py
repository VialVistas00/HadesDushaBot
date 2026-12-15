import os
import re
import base64

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
SD = os.path.join(RAW1, "Scripts")
TXT = os.path.join(RAW1, "Game", "Text", "zh-CN")

lines = []

# 1) DeathLoopData.lua 里 Megaera_ChoiceText 附近
p = os.path.join(SD, "DeathLoopData.lua")
txt = open(p, encoding="utf-8", errors="ignore").read()
alllines = txt.split("\n")

lines.append("=== DeathLoopData.lua 里 Megaera_ChoiceText 出现位置 ===")
for i, l in enumerate(alllines, 1):
    if "Megaera_ChoiceText" in l or "MegaeraChoice" in l:
        lines.append(f"  L{i}: {l.strip()[:160]}")

lines.append("")
lines.append("=== 找 Thanatos 相关 Choice / Romance ===")
for i, l in enumerate(alllines, 1):
    if re.search(r"Thanatos.*(Choice|Romance|Gift|Love)", l, re.I):
        lines.append(f"  L{i}: {l.strip()[:160]}")

lines.append("")
lines.append("=== 找 Romance 相关关键词 ===")
for kw in ["Romance", "romance", "Lover", "lover", "ChoiceText", "RelationshipTrack"]:
    cnt = txt.count(kw)
    if cnt:
        lines.append(f"  {kw}: {cnt} 次")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
