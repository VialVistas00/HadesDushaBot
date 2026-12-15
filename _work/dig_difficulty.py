import os
import re
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = []

# 1) IsBossDifficultyShrineUpgradeActive 函数实现
for fn in sorted(os.listdir(SD2)):
    if not fn.endswith(".lua"):
        continue
    fp = os.path.join(SD2, fn)
    try:
        c = open(fp, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    if "IsBossDifficultyShrineUpgradeActive" in c:
        cl = c.split("\n")
        for i, l in enumerate(cl, 1):
            if "IsBossDifficultyShrineUpgradeActive" in l:
                lines.append(f"{fn}:{i}: {l.strip()[:150]}")
        # 若是定义处，读完整函数
        m = re.search(r'function IsBossDifficultyShrineUpgradeActive[^\n]*\n', c)
        if m:
            s = c[:m.start()].count("\n")
            lines.append(f"--- 函数体 {fn} L{s+1} ---")
            for j in range(s, min(s + 18, len(cl))):
                lines.append(f"  {cl[j].rstrip()}")

lines.append("")
lines.append("=== 锤子（WeaponUpgrade / Hammer）中文名 ===")
p = os.path.join(TXT, "HelpText.zh-CN.sjson")
txt = open(p, encoding="utf-8", errors="ignore").read()
alll = txt.split("\n")
cnt = 0
for i, l in enumerate(alll):
    if re.search(r'Hammer|WeaponUpgrade', l) and "Id =" in l:
        for j in range(i, min(i + 5, len(alll))):
            lines.append(f"  L{j+1}: {alll[j].strip()[:130]}")
        cnt += 1
        if cnt > 6:
            break

lines.append("")
lines.append("=== 难度相关中文（Shrine/BossDifficulty）===")
cnt = 0
for i, l in enumerate(alll):
    if ("难度" in l or "Boss" in l) and ("DisplayName" in l or "Description" in l):
        lines.append(f"  L{i+1}: {l.strip()[:140]}")
        cnt += 1
        if cnt > 15:
            break

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
