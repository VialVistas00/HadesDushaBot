# -*- coding: utf-8 -*-
"""lookup 补丁后的穷举验证：24 形态 × 多种问法。
重点回归：
  - "矛的第四形态"（原查不到）
  - "盾 4"（原会张冠李戴成剑1）
  - "弓 2"（原会张冠李戴成盾2）
  - "涅墨西斯"（原指向废弃 TraitName）
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import recipe_lookup as R

EXPECT = {
    ("剑", 1): ["SwordBaseUpgradeTrait"],
    ("剑", 2): ["SwordCriticalParryTrait"],
    ("剑", 3): ["DislodgeAmmoTrait"],
    ("剑", 4): ["SwordConsecrationTrait"],
    ("矛", 1): ["SpearBaseUpgradeTrait"],
    ("矛", 2): ["SpearTeleportTrait"],
    ("矛", 3): ["SpearWeaveTrait"],
    ("矛", 4): ["SpearSpinTravel"],
    ("盾", 1): ["ShieldBaseUpgradeTrait"],
    ("盾", 2): ["ShieldRushBonusProjectileTrait", "aspect_shield2"],
    ("盾", 3): ["ShieldTwoShieldTrait", "aspect_shield3"],
    ("盾", 4): ["ShieldLoadAmmoTrait"],
    ("弓", 1): ["BowBaseUpgradeTrait"],
    ("弓", 2): ["BowMarkHomingTrait"],
    ("弓", 3): ["BowLoadAmmoTrait"],
    ("弓", 4): ["BowBondTrait"],
    ("拳", 1): ["FistBaseUpgradeTrait"],
    ("拳", 2): ["FistVacuumTrait"],
    ("拳", 3): ["FistWeaveTrait"],
    ("拳", 4): ["FistDetonateTrait"],
    ("炮", 1): ["GunBaseUpgradeTrait"],
    ("炮", 2): ["GunGrenadeSelfEmpowerTrait"],
    ("炮", 3): ["GunManualReloadTrait"],
    ("炮", 4): ["GunLoadedGrenadeTrait"],
}
FULL = {"剑": "冥界之刃", "矛": "永恒之矛", "盾": "混沌之盾",
        "弓": "索心弓", "拳": "双子之拳", "炮": "狮鹫坚炮"}
CN = {1: "一", 2: "二", 3: "三", 4: "四"}
NAME = {
    ("剑",1):"扎格列欧斯",("剑",2):"涅墨西斯",("剑",3):"波塞冬",("剑",4):"亚瑟",
    ("矛",1):"扎格列欧斯",("矛",2):"阿喀琉斯",("矛",3):"哈迪斯",("矛",4):"关羽",
    ("盾",1):"扎格列欧斯",("盾",2):"卡俄斯",("盾",3):"宙斯",("盾",4):"贝奥武夫",
    ("弓",1):"扎格列欧斯",("弓",2):"喀戎",("弓",3):"赫拉",("弓",4):"罗摩",
    ("拳",1):"扎格列欧斯",("拳",2):"塔罗斯",("拳",3):"得墨忒尔",("拳",4):"吉尔伽美什",
    ("炮",1):"扎格列欧斯",("炮",2):"厄里斯",("炮",3):"赫斯提亚",("炮",4):"路西法",
}

FAIL = []
def T(q, key, note=""):
    r = R.lookup(q)
    rid = (r or {}).get("id")
    ok = rid in EXPECT[key]
    if not ok:
        FAIL.append((q, key, rid))
        print("  [FAIL] %-22s -> %-32s 期望 %s %s" % (q, rid, EXPECT[key], note))
    return ok, rid

print("=" * 82)
print("一、24 形态 × 编号 / 中文数字 / 全名序号")
print("=" * 82)
bad0 = len(FAIL)
for w in ["剑", "矛", "盾", "弓", "拳", "炮"]:
    for n in (1, 2, 3, 4):
        k = (w, n)
        T("%s%d" % (w, n), k)
        T("%s%s" % (w, CN[n]), k)
        T("%s第%d形态" % (FULL[w], n), k)
        T("%s第%s形态" % (FULL[w], CN[n]), k)
    print("  %s 4 形态 × 4 问法 完成" % FULL[w])
print("  小计失败:", len(FAIL) - bad0)

print()
print("=" * 82)
print("二、本轮重点回归（曾出错的问法）")
print("=" * 82)
REG = [
    ("矛的第四形态",   ("矛", 4), "docstring 承诺支持，原查不到"),
    ("盾 4",          ("盾", 4), "原会答成剑1（全库 fallback 张冠李戴）"),
    ("盾4形态",        ("盾", 4), "带后缀"),
    ("弓 2",          ("弓", 2), "原会答成盾2"),
    ("弓2形态",        ("弓", 2), "带后缀"),
    ("拳 3",          ("拳", 3), "原会答成 aspect_shield3"),
    ("炮 1",          ("炮", 1), "原会答成 aspect_map_all"),
    ("涅墨西斯",       ("剑", 2), "原指向废弃 SwordAmmoWaveTrait"),
    ("涅墨西斯形态",    ("剑", 2), "原指向废弃 ID"),
    ("第二个盾形态",    ("盾", 2), "原查不到"),
    ("第三个盾形态",    ("盾", 3), "原查不到"),
]
bad1 = len(FAIL)
for q, k, note in REG:
    ok, rid = T(q, k, note)
    print("  %s %-16s -> %-32s  (%s)" % ("OK " if ok else "FAIL", q, rid, note))
print("  小计失败:", len(FAIL) - bad1)

print()
print("=" * 82)
print("三、俗称（角色名）")
print("=" * 82)
bad2 = len(FAIL)
for w in ["剑", "矛", "盾", "弓", "拳", "炮"]:
    for n in (2, 3, 4):
        nm = NAME[(w, n)]
        ok, rid = T(nm, (w, n))
print("  小计失败:", len(FAIL) - bad2)

print()
print("=" * 82)
print("四、只问武器名（应返回形态对照总表 aspect_map_all）")
print("=" * 82)
bad3 = len(FAIL)
for w in ["剑", "矛", "盾", "弓", "拳", "炮"]:
    r = R.lookup(FULL[w])
    rid = (r or {}).get("id")
    ok = rid == "aspect_map_all"
    print("  %s %-6s -> %s" % ("OK " if ok else "FAIL", FULL[w], rid))
    if not ok:
        FAIL.append((FULL[w], "aspect_map_all", rid))
print("  小计失败:", len(FAIL) - bad3)

print()
print("=" * 82)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for q, k, rid in FAIL:
    print("  - %s 期望 %s 实际 %s" % (q, k, rid))
print("=" * 82)
sys.exit(0 if not FAIL else 1)
