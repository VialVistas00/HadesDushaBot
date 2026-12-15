import io
import sys
import os
import re
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
wud = open(os.path.join(SD1, "WeaponUpgradeData.lua"), encoding="utf-8", errors="ignore").read()
wlines = wud.split("\n")

# 逐个形态打印「TraitName 行号 + 该行缩进 + 向上第一个同缩进 { 的行号」
TRAITS = [
    "SwordBaseUpgradeTrait", "SwordCriticalParryTrait", "DislodgeAmmoTrait", "SwordConsecrationTrait",
    "SpearBaseUpgradeTrait", "SpearTeleportTrait", "SpearWeaveTrait", "SpearSpinTravel",
    "ShieldBaseUpgradeTrait", "ShieldRushBonusProjectileTrait", "ShieldTwoShieldTrait", "ShieldLoadAmmoTrait",
    "BowBaseUpgradeTrait", "BowMarkHomingTrait", "BowLoadAmmoTrait", "BowBondTrait",
    "FistBaseUpgradeTrait", "FistVacuumTrait", "FistWeaveTrait", "FistDetonateTrait",
    "GunBaseUpgradeTrait", "GunGrenadeSelfEmpowerTrait", "GunManualReloadTrait", "GunLoadedGrenadeTrait",
]

for t in TRAITS:
    for i, l in enumerate(wlines):
        if 'TraitName = "%s"' % t in l:
            ind = len(l) - len(l.lstrip("\t"))
            # 向上找同缩进的 {
            up = None
            for k in range(i, max(0, i - 40), -1):
                kind = len(wlines[k]) - len(wlines[k].lstrip("\t"))
                if kind == ind and wlines[k].strip() == "{":
                    up = k
                    break
            # 从那个 { 向下配平
            if up is None:
                print("%-40s 未找到块开始" % t)
                break
            depth = 0
            end = up
            for j in range(up, min(up + 60, len(wlines))):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    end = j
                    break
            has_cost = "Costs" in "\n".join(wlines[up:end + 1])
            has_req = "RequiredTextLines" in "\n".join(wlines[up:end + 1])
            print("%-40s L%-4d-%d  Costs=%-5s Req=%-5s" % (t, up + 1, end + 1, has_cost, has_req))
            break
