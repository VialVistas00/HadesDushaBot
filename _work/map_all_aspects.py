import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
TXT1 = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"

# 一次性把六把武器所有形态的「序号 -> TraitName -> 中文名」全对一遍
WEAPONS = ["SwordWeapon", "SpearWeapon", "ShieldWeapon", "BowWeapon", "FistWeapon", "GunWeapon"]

p = os.path.join(SD1, "WeaponUpgradeData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

help_txt = open(os.path.join(TXT1, "HelpText.zh-CN.sjson"), encoding="utf-8", errors="ignore").read()


def cn_name(trait):
    m = re.search(r'Id\s*=\s*"' + re.escape(trait) + r'"\s*\n\s*DisplayName\s*=\s*"([^"]+)"', help_txt)
    return m.group(1) if m else "?"


for w in WEAPONS:
    m = re.search(r"^\t" + w + r"\s*=\s*$", c, re.M)
    if not m:
        print(w, "未找到")
        continue
    s = c[: m.start()].count("\n")
    print("=" * 58)
    print(w)
    # 逐个顶层 { } 块扫描
    depth = 0
    idx = 0
    block_start = None
    for i in range(s, min(s + 220, len(lines))):
        line = lines[i]
        if line.strip() == "{" and depth == 1:
            block_start = i
        depth += line.count("{") - line.count("}")
        if block_start is not None and depth == 1 and line.strip().startswith("}"):
            seg = "\n".join(lines[block_start: i + 1])
            tm = re.search(r'TraitName\s*=\s*"([^"]+)"', seg)
            rit = re.search(r'RequiredInvestmentTraitName\s*=\s*"([^"]+)"', seg)
            img = re.search(r'Image\s*=\s*"Codex_Portrait_(\w+)"', seg)
            trait = tm.group(1) if tm else (rit.group(1) if rit else None)
            idx += 1
            if trait:
                print("  形态%d: %-38s -> %s" % (idx, trait, cn_name(trait)))
            block_start = None
        if depth == 0 and i > s + 2:
            break
