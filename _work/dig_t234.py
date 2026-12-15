import os
import re
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

# 1) 找 MetaUpgrade 的中文名（一般在 HelpText 里以 MetaUpgradeBossDifficultyShrineUpgrade 形式）
for tf in os.listdir(TXT):
    if not tf.endswith(".sjson"):
        continue
    p = os.path.join(TXT, tf)
    txt = open(p, encoding="utf-8", errors="ignore").read()
    if "BossDifficultyShrineUpgrade" not in txt:
        continue
    alll = txt.split("\n")
    for i, l in enumerate(alll):
        if re.search(r'Id\s*=\s*"[^"]*BossDifficultyShrineUpgrade[^"]*"', l):
            lines.append(f"[{tf}] L{i+1}")
            for j in range(i, min(i + 6, len(alll))):
                lines.append(f"    {alll[j].strip()[:140]}")
            lines.append("")

# 2) WorldUpgradeBossDifficultyT2/T3/T4 的材料
p = os.path.join(SD2, "WorldUpgradeData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")
for t in ("WorldUpgradeBossDifficultyT2", "WorldUpgradeBossDifficultyT3", "WorldUpgradeBossDifficultyT4"):
    m = re.search(r'^\t' + t + r'\s*=\s*$', src, re.M)
    if not m:
        lines.append(f"=== {t}: 未找到 ===")
        continue
    s = src[:m.start()].count("\n")
    lines.append(f"=== {t} (L{s+1}) ===")
    depth = 0
    for i in range(s, min(s + 30, len(alll))):
        lines.append(f"  {alll[i].rstrip()}")
        depth += alll[i].count("{") - alll[i].count("}")
        if i > s + 2 and depth <= 0:
            break
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
