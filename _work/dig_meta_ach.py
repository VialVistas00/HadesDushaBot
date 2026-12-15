import os
import re
import base64

KB = r"D:\hades-kb"
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

lines = []

TARGETS = ["HealthMetaUpgrade", "MoneyMetaUpgrade", "AchFoundKeepsakes", "AchMaxedAnyAspect"]

# 直接全目录搜这些 Id 出现在哪些文件
for t in TARGETS:
    lines.append(f"=== {t} ===")
    found = False
    for fn in os.listdir(TXT1):
        if not fn.endswith(".sjson"):
            continue
        p = os.path.join(TXT1, fn)
        c = open(p, encoding="utf-8", errors="ignore").read()
        if f'"{t}"' not in c and f'Id = "{t}"' not in c:
            continue
        cl = c.split("\n")
        for i, l in enumerate(cl):
            if t in l:
                lines.append(f"  [{fn}] L{i+1}: {l.strip()[:120]}")
                for j in range(i + 1, min(i + 5, len(cl))):
                    lines.append(f"      {cl[j].strip()[:120]}")
                found = True
                break
        if found:
            break
    if not found:
        lines.append("  (所有 zh-CN 文件里都没有)")
    lines.append("")

# 看 MacroText（成就在里面？）
lines.append("=== 各文件是否含 Ach 前缀 ===")
for fn in os.listdir(TXT1):
    if not fn.endswith(".sjson"):
        continue
    p = os.path.join(TXT1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    n = len(re.findall(r'Id\s*=\s*"Ach', c))
    if n:
        lines.append(f"  {fn}: {n} 个 Ach 条目")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
