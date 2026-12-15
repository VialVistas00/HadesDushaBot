import io
import sys
import os
import re
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
wud = open(os.path.join(SD1, "WeaponUpgradeData.lua"), encoding="utf-8", errors="ignore").read()
wlines = wud.split("\n")

# 直接按「武器段内的第 N 个顶层 { 块」定位
WEAPONS = ["SwordWeapon", "SpearWeapon", "ShieldWeapon", "BowWeapon", "FistWeapon", "GunWeapon"]

for w in WEAPONS:
    m = re.search(r"^\t" + w + r"\s*=\s*$", wud, re.M)
    if not m:
        print(w, "MISS")
        continue
    start_line = wud[: m.start()].count("\n")
    # 从 start_line 找到武器对象的 {
    i = start_line
    while i < len(wlines) and wlines[i].strip() != "{":
        i += 1
    base_indent = len(wlines[i]) - len(wlines[i].lstrip("\t"))
    i += 1
    print("=" * 55)
    print(w, "（武器 { 在 L%d，缩进 %d）" % (i, base_indent))

    idx = 0
    while i < len(wlines):
        line = wlines[i]
        ind = len(line) - len(line.lstrip("\t"))
        if line.strip() == "}":
            # 武器段结束
            break
        if line.strip() == "{" and ind == base_indent + 1:
            # 一个形态块开始
            depth = 0
            j = i
            while j < len(wlines):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    break
                j += 1
            idx += 1
            seg = "\n".join(x for x in wlines[i: j + 1] if not x.strip().startswith("--"))
            tm = re.search(r'TraitName\s*=\s*"([^"]+)"', seg)
            rm = re.search(r'RequiredInvestmentTraitName\s*=\s*"([^"]+)"', seg)
            cm = re.search(r'Costs\s*=\s*\{([^}]*)\}', seg)
            qm = re.search(r'RequiredTextLines\s*=\s*\{([^}]*)\}', seg)
            trait = tm.group(1) if tm else (rm.group(1) if rm else "?")
            costs = cm.group(1).strip() if cm else "无"
            req = qm.group(1).strip() if qm else "无"
            print("  形态%d L%-4d-%-4d %-38s costs=%-18s req=%s" % (
                idx, i + 1, j + 1, trait, costs, req))
            i = j + 1
            continue
        i += 1
