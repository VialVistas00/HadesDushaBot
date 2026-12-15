import os
import re
import json
import base64

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
RAW2 = os.path.join(KB, "raw", "hades2")

lines = []

# 1) 从 WeaponUpgradeData.lua 提取所有形态 Id
for game, raw in (("hades1", RAW1), ("hades2", RAW2)):
    lines.append(f"=== {game} 武器形态（WeaponUpgradeData）===")
    for cand in ("WeaponUpgradeData.lua", "WeaponUpgradeData_Localization.lua"):
        p = os.path.join(raw, "Scripts", cand)
        if not os.path.isfile(p):
            continue
        txt = open(p, encoding="utf-8", errors="ignore").read()
        # 找形如 TraitName = "XxxTrait"
        traits = re.findall(r'TraitName\s*=\s*"([A-Za-z0-9_]+)"', txt)
        seen = []
        for t in traits:
            if t not in seen:
                seen.append(t)
        lines.append(f"  {cand}: {len(seen)} 个 TraitName")
        for t in seen[:30]:
            lines.append(f"    {t}")

lines.append("")

# 2) 找武器 Id 与中文名（从 zh-CN 文本）
lines.append("=== 武器/形态中文名（zh-CN WeaponUpgradeText）===")
p = os.path.join(RAW1, "Game", "Text", "zh-CN")
if os.path.isdir(p):
    for fn in os.listdir(p):
        if "Weapon" in fn:
            lines.append(f"  [文件] {fn}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
