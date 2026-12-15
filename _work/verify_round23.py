# -*- coding: utf-8 -*-
"""23:00 轮次验证。"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import recipe_lookup as R

FAIL = []
def chk(cond, msg):
    print(("  [OK] " if cond else "  [FAIL] ") + msg)
    if not cond:
        FAIL.append(msg)

print("=" * 80)
print("A) 本轮新建 2 条")
print("=" * 80)
for q in ["杖1特攻", "杖特攻", "女巫之杖特攻", "ProjectileStaffBall", "杖1特攻打特效还是物理"]:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    a = (r or {}).get("answer") or ""
    ok = rid == "h2_staff_special" and "Damage = 40" in a and "没有" in a
    chk(ok, "%-24s -> %-24s" % (q, str(rid)))

for q in ["双重祝福", "双审批", "双神祝福", "DuoBoon", "双重祝福怎么出"]:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    a = (r or {}).get("answer") or ""
    ok = rid == "h2_duo_boon" and "IsDuoBoon" in a and "SeleneDuosUnlocked" in a
    chk(ok, "%-24s -> %-24s" % (q, str(rid)))

print()
print("=" * 80)
print("B) 「杖1特攻」不再错答成 hades1 武器表")
print("=" * 80)
for q in ["杖1特攻", "杖特攻伤害", "女巫之杖伤害类型"]:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    chk(rid != "aspect_map_all", "%-20s -> %-24s （不是武器表）" % (q, str(rid)))

print()
print("=" * 80)
print("C) 上一轮成果无回归")
print("=" * 80)
CASES = [
    ("强弓手", "enemy_shadebow_unit"),
    ("形态界面怎么开", "aspects_ui_unlock"),
    ("爱神特攻", "val_aphrodite_secondary"),
    ("盾2", "aspect_shield2"),
    ("盾3", "aspect_shield3"),
    ("混沌之盾", "aspect_map_all"),
    ("冥界之刃", "aspect_map_all"),
    ("弓2", "BowMarkHomingTrait"),
    ("矛的第四形态", "SpearSpinTravel"),
    ("涅墨西斯", "SwordCriticalParryTrait"),
]
for q, want in CASES:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    chk(rid == want, "%-16s -> %-32s" % (q, str(rid)))

print()
print("=" * 80)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for f in FAIL:
    print("  -", f)
print("=" * 80)
sys.exit(0 if not FAIL else 1)
