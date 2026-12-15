import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
TXT1 = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"

p = os.path.join(SD1, "WeaponUpgradeData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")
help_txt = open(os.path.join(TXT1, "HelpText.zh-CN.sjson"), encoding="utf-8", errors="ignore").read()

WEAPON_CN = {
    "SwordWeapon": "冥界之刃", "SpearWeapon": "永恒之矛", "ShieldWeapon": "混沌之盾",
    "BowWeapon": "索心弓", "FistWeapon": "双子之拳", "GunWeapon": "狮鹫坚炮",
}
WEAPON_SHORT = {
    "SwordWeapon": "剑", "SpearWeapon": "矛", "ShieldWeapon": "盾",
    "BowWeapon": "弓", "FistWeapon": "拳", "GunWeapon": "炮",
}


def cn(trait):
    m = re.search(r'Id\s*=\s*"' + re.escape(trait) + r'"\s*\n\s*DisplayName\s*=\s*"([^"]+)"', help_txt)
    return m.group(1) if m else "?"


result = {}
for w, wcn in WEAPON_CN.items():
    m = re.search(r"^\t" + w + r"\s*=\s*$", c, re.M)
    if not m:
        continue
    s = c[: m.start()].count("\n")
    depth = 0
    block_start = None
    idx = 0
    items = []
    for i in range(s, min(s + 240, len(lines))):
        line = lines[i]
        if line.strip() == "{" and depth == 1:
            block_start = i
        depth += line.count("{") - line.count("}")
        if block_start is not None and depth == 1 and line.strip().startswith("}"):
            seg_lines = lines[block_start: i + 1]
            # 剔掉被注释的行
            seg = "\n".join(x for x in seg_lines if not x.strip().startswith("--"))
            tm = re.search(r'TraitName\s*=\s*"([^"]+)"', seg)
            rit = re.search(r'RequiredInvestmentTraitName\s*=\s*"([^"]+)"', seg)
            trait = tm.group(1) if tm else (rit.group(1) if rit else None)
            idx += 1
            if trait:
                items.append((idx, trait, cn(trait)))
            block_start = None
        if depth == 0 and i > s + 2:
            break
    result[w] = (wcn, items)

print("=== 六把武器 × 四形态 · 权威映射 ===")
for w, (wcn, items) in result.items():
    print("\n【%s】（%s）" % (wcn, WEAPON_SHORT[w]))
    for idx, trait, name in items:
        print("  %s%d = %-10s  %s" % (WEAPON_SHORT[w], idx, name, trait))
