# -*- coding: utf-8 -*-
"""22:00 轮次验证：
A) 本轮新建 3 条能命中且答案内容正确（非占位符）
B) 「强弓手」不再错答成武器形态表
C) 上一轮的「只问武器名→总表」没被敌人词排除破坏
"""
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
print("A) 本轮新建 3 条")
print("=" * 80)

# 1 强弓手
for q in ["强弓手", "ShadeBowUnit", "Strongbow", "强弓手射几箭", "弓箭手"]:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    a = (r or {}).get("answer") or ""
    ok = rid == "enemy_shadebow_unit" and "ShadeBowRanged" in a and "查不到" in a
    chk(ok, "%-14s -> %-24s %s" % (q, str(rid), "含武器参数+清扫说明" if ok else "内容不符"))

# 2 形态界面
for q in ["形态界面怎么开", "武器形态界面", "AspectsUnlocked"]:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    a = (r or {}).get("answer") or ""
    ok = rid == "aspects_ui_unlock" and "六把武器" in a and "泰坦之血" in a
    chk(ok, "%-14s -> %-24s %s" % (q, str(rid), "含两个条件" if ok else "内容不符"))

# 3 爱神特攻
for q in ["爱神特攻", "心碎乱舞", "爱神特攻倍率", "AphroditeSecondaryTrait"]:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    a = (r or {}).get("answer") or ""
    ok = rid == "val_aphrodite_secondary" and "1.8" in a and "1.3" in a
    chk(ok, "%-26s -> %-24s %s" % (q, str(rid), "含倍率表" if ok else "内容不符"))

print()
print("=" * 80)
print("B) 「强弓手」不再错答成武器形态表")
print("=" * 80)
for q in ["强弓手", "弓箭手", "强弓手射几箭", "弓"]:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    if q == "弓":
        chk(rid == "aspect_map_all", "%-12s -> %-24s （武器名仍走总表，符合预期）" % (q, str(rid)))
    else:
        chk(rid != "aspect_map_all" and rid is not None,
            "%-12s -> %-24s （不再是武器表）" % (q, str(rid)))

print()
print("=" * 80)
print("C) 上一轮「只问武器名→总表」无回归")
print("=" * 80)
FULL = {"冥界之刃": "aspect_map_all", "永恒之矛": "aspect_map_all",
        "混沌之盾": "aspect_map_all", "索心弓": "aspect_map_all",
        "双子之拳": "aspect_map_all", "狮鹫坚炮": "aspect_map_all"}
for w, want in FULL.items():
    r = R.lookup(w)
    rid = (r or {}).get("id")
    chk(rid == want, "%-8s -> %s" % (w, str(rid)))

print()
print("=" * 80)
print("D) 24 形态编号问法抽查（不该被敌人词表误伤）")
print("=" * 80)
CASES = [("盾2", "aspect_shield2"), ("盾3", "aspect_shield3"),
         ("盾 4", "ShieldLoadAmmoTrait"), ("弓2", "BowMarkHomingTrait"),
         ("拳 3", "FistWeaveTrait"), ("矛的第四形态", "SpearSpinTravel"),
         ("剑2", "SwordCriticalParryTrait")]
for q, want in CASES:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    chk(rid == want, "%-14s -> %-32s" % (q, str(rid)))

print()
print("=" * 80)
print("总计:", "全部通过" if not FAIL else "失败 %d 项" % len(FAIL))
for f in FAIL:
    print("  -", f)
print("=" * 80)
sys.exit(0 if not FAIL else 1)
