import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

LIB = r"D:\hades-kb\index\recipe_lib.json"
lib = json.loads(open(LIB, encoding="utf-8").read())
h1 = lib.get("hades1", {})

# 权威映射
MAP = {
    "SwordWeapon": ("剑", "冥界之刃", [
        ("SwordBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("SwordCriticalParryTrait", 2, "涅墨西斯形态"),
        ("DislodgeAmmoTrait", 3, "波塞冬形态"),
        ("SwordConsecrationTrait", 4, "亚瑟形态"),
    ]),
    "SpearWeapon": ("矛", "永恒之矛", [
        ("SpearBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("SpearTeleportTrait", 2, "阿喀琉斯形态"),
        ("SpearWeaveTrait", 3, "哈迪斯形态"),
        ("SpearSpinTravel", 4, "关羽形态"),
    ]),
    "ShieldWeapon": ("盾", "混沌之盾", [
        ("ShieldBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("ShieldRushBonusProjectileTrait", 2, "卡俄斯形态"),
        ("ShieldTwoShieldTrait", 3, "宙斯形态"),
        ("ShieldLoadAmmoTrait", 4, "贝奥武夫形态"),
    ]),
    "BowWeapon": ("弓", "索心弓", [
        ("BowBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("BowMarkHomingTrait", 2, "喀戎形态"),
        ("BowLoadAmmoTrait", 3, "赫拉形态"),
        ("BowBondTrait", 4, "罗摩形态"),
    ]),
    "FistWeapon": ("拳", "双子之拳", [
        ("FistBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("FistVacuumTrait", 2, "塔罗斯形态"),
        ("FistWeaveTrait", 3, "得墨忒尔形态"),
        ("FistDetonateTrait", 4, "吉尔伽美什形态"),
    ]),
    "GunWeapon": ("炮", "狮鹫坚炮", [
        ("GunBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("GunGrenadeSelfEmpowerTrait", 2, "厄里斯形态"),
        ("GunManualReloadTrait", 3, "赫斯提亚形态"),
        ("GunLoadammoTrait", 4, "路西法形态"),
    ]),
}
# 修正 spelling
MAP["GunWeapon"] = ("炮", "狮鹫坚炮", [
    ("GunBaseUpgradeTrait", 1, "扎格列欧斯形态"),
    ("GunGrenadeSelfEmpowerTrait", 2, "厄里斯形态"),
    ("GunManualReloadTrait", 3, "赫斯提亚形态"),
    ("GunLoadedGrenadeTrait", 4, "路西法形态"),
])

CN_NUM = {1: "一", 2: "二", 3: "三", 4: "四"}

# 收集所有「形态名 -> 序号」的反向表，用于清理错别名
ALL_ASPECT_NAMES = set()
for w, (short, wcn, items) in MAP.items():
    for trait, idx, name in items:
        ALL_ASPECT_NAMES.add(name)

fixed = 0
cleaned = 0

for w, (short, wcn, items) in MAP.items():
    for trait, idx, name in items:
        r = h1.get(trait)
        if not r:
            print("  [缺条目] %s" % trait)
            continue

        # 1) 修正 title / weapon
        old_title = r.get("title")
        if old_title != name:
            r["title"] = name
            fixed += 1
        r["weapon"] = wcn

        # 2) 重建别名：本形态的所有正确叫法 + 原始 TraitName
        new_aliases = [
            trait,
            name,
            name.replace("形态", "") + "形态",
            "%s%d" % (short, idx),
            "%s%s" % (short, CN_NUM[idx]),
            "%s%d是什么" % (short, idx),
            "%s%s是什么" % (short, CN_NUM[idx]),
            "%s的%s形态" % (wcn, name.replace("形态", "")),
            "%s第%d形态" % (wcn, idx),
            "%s形态" % (wcn,) if False else "%s%s" % (wcn, name),
            "%s怎么解锁" % name,
        ]
        # 去重保序
        seen = set()
        final = []
        for a in new_aliases:
            a = (a or "").strip()
            if a and a not in seen:
                seen.add(a)
                final.append(a)
        r["aliases"] = final

# 3) 清理其它条目里「把别的形态名当别名」的污染
#    例如 ShieldLoadAmmoTrait（贝奥武夫）里有 '卡俄斯' 别名 → 应删
for trait, r in h1.items():
    if not isinstance(r, dict):
        continue
    al = r.get("aliases") or []
    title = r.get("title") or ""
    keep = []
    for a in al:
        # 如果某个形态名 ≠ 本条目形态名，但被当别名用，删掉
        if a in ALL_ASPECT_NAMES and a != title:
            cleaned += 1
            continue
        keep.append(a)
    if keep != al:
        r["aliases"] = keep

open(LIB, "w", encoding="utf-8").write(json.dumps(lib, ensure_ascii=False))
print("[OK] title 修正 %d 处" % fixed)
print("[OK] 清理错别名 %d 个" % cleaned)
print("hades1:", len(h1), "条")
