import os
import re
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

# 1) BossDifficultyShrineUpgrade 定义（多半在 ShrineData / MetaUpgradeData）
for fn in ("ShrineData.lua", "MetaUpgradeData.lua", "ShrineLogic.lua"):
    p = os.path.join(SD2, fn)
    if not os.path.isfile(p):
        continue
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "BossDifficultyShrineUpgrade" not in c:
        continue
    cl = c.split("\n")
    lines.append(f"=== {fn} ===")
    for i, l in enumerate(cl, 1):
        if "BossDifficultyShrineUpgrade" in l:
            lines.append(f"  L{i}: {l.strip()[:150]}")
            if i < 6:
                continue
    lines.append("")

# 2) 中文名
for tf in ("HelpText.zh-CN.sjson", "CodexText.zh-CN.sjson", "TraitText.zh-CN.sjson"):
    p = os.path.join(TXT, tf)
    if not os.path.isfile(p):
        continue
    txt = open(p, encoding="utf-8", errors="ignore").read()
    alll = txt.split("\n")
    for i, l in enumerate(alll):
        if "BossDifficultyShrineUpgrade" in l:
            lines.append(f"=== {tf} L{i+1} ===")
            for j in range(max(0, i - 2), min(i + 6, len(alll))):
                lines.append(f"  L{j+1}: {alll[j].strip()[:140]}")
            lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
