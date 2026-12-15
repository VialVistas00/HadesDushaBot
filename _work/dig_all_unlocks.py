import io
import sys
import os
import re
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
DLG = r"D:\hades-kb\index\dialogs.json"
dlg = json.loads(open(DLG, encoding="utf-8").read())

# 24 个形态的 TraitName
TRAITS = [
    ("剑", 1, "SwordBaseUpgradeTrait", "扎格列欧斯形态"),
    ("剑", 2, "SwordCriticalParryTrait", "涅墨西斯形态"),
    ("剑", 3, "DislodgeAmmoTrait", "波塞冬形态"),
    ("剑", 4, "SwordConsecrationTrait", "亚瑟形态"),
    ("矛", 1, "SpearBaseUpgradeTrait", "扎格列欧斯形态"),
    ("矛", 2, "SpearTeleportTrait", "阿喀琉斯形态"),
    ("矛", 3, "SpearWeaveTrait", "哈迪斯形态"),
    ("矛", 4, "SpearSpinTravel", "关羽形态"),
    ("盾", 1, "ShieldBaseUpgradeTrait", "扎格列欧斯形态"),
    ("盾", 2, "ShieldRushBonusProjectileTrait", "卡俄斯形态"),
    ("盾", 3, "ShieldTwoShieldTrait", "宙斯形态"),
    ("盾", 4, "ShieldLoadAmmoTrait", "贝奥武夫形态"),
    ("弓", 1, "BowBaseUpgradeTrait", "扎格列欧斯形态"),
    ("弓", 2, "BowMarkHomingTrait", "喀戎形态"),
    ("弓", 3, "BowLoadAmmoTrait", "赫拉形态"),
    ("弓", 4, "BowBondTrait", "罗摩形态"),
    ("拳", 1, "FistBaseUpgradeTrait", "扎格列欧斯形态"),
    ("拳", 2, "FistVacuumTrait", "塔罗斯形态"),
    ("拳", 3, "FistWeaveTrait", "得墨忒尔形态"),
    ("拳", 4, "FistDetonateTrait", "吉尔伽美什形态"),
    ("炮", 1, "GunBaseUpgradeTrait", "扎格列欧斯形态"),
    ("炮", 2, "GunGrenadeSelfEmpowerTrait", "厄里斯形态"),
    ("炮", 3, "GunManualReloadTrait", "赫斯提亚形态"),
    ("炮", 4, "GunLoadedGrenadeTrait", "路西法形态"),
]

# 1) 从 WeaponUpgradeData 取每个形态的 GameStateRequirements
wud = open(os.path.join(SD1, "WeaponUpgradeData.lua"), encoding="utf-8", errors="ignore").read()
wlines = wud.split("\n")

def block_of(trait):
    for i, l in enumerate(wlines):
        if 'TraitName = "%s"' % trait in l:
            start = i
            while start > 0 and wlines[start].strip() != "{":
                start -= 1
            depth = 0
            for j in range(start, min(start + 45, len(wlines))):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    return wlines[start: j + 1]
    return []

print("=" * 60)
print("每个形态的解锁对话（RequiredTextLines）")
print("=" * 60)
for short, idx, trait, name in TRAITS:
    b = block_of(trait)
    txt = "\n".join(b)
    reqs = re.findall(r'RequiredTextLines\s*=\s*\{([^}]*)\}', txt)
    events = []
    for r in reqs:
        for e in r.split(","):
            e = e.strip().strip('"')
            if e:
                events.append(e)
    print("\n%s%d %s (%s)" % (short, idx, name, trait))
    if not events:
        print("   → 无 RequiredTextLines（默认解锁或纯商店购买）")
    for e in events:
        n = len(dlg.get(e, []))
        print("   → %s  [对话 %d 条]" % (e, n))
