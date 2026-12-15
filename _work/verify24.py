import io
import sys
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

LIB = r"D:\hades-kb\index\recipe_lib.json"
lib = json.loads(open(LIB, encoding="utf-8").read())
h1 = lib["hades1"]

TRAITS = [
    "SwordBaseUpgradeTrait", "SwordCriticalParryTrait", "DislodgeAmmoTrait", "SwordConsecrationTrait",
    "SpearBaseUpgradeTrait", "SpearTeleportTrait", "SpearWeaveTrait", "SpearSpinTravel",
    "ShieldBaseUpgradeTrait", "ShieldRushBonusProjectileTrait", "ShieldTwoShieldTrait", "ShieldLoadAmmoTrait",
    "BowBaseUpgradeTrait", "BowMarkHomingTrait", "BowLoadAmmoTrait", "BowBondTrait",
    "FistBaseUpgradeTrait", "FistVacuumTrait", "FistWeaveTrait", "FistDetonateTrait",
    "GunBaseUpgradeTrait", "GunGrenadeSelfEmpowerTrait", "GunManualReloadTrait", "GunLoadedGrenadeTrait",
]

print("=== 24 个形态条目核查 ===")
ok = 0
for t in TRAITS:
    r = h1.get(t)
    if not r:
        print("[缺] %s" % t)
        continue
    has_ans = bool(r.get("answer"))
    has_dlg = "要听" in (r.get("answer") or "")
    kind = r.get("kind")
    title = (r.get("title") or "")[:38]
    mark = "OK" if has_ans else "无答案"
    extra = " +原话" if has_dlg else ""
    print("[%s] %-38s %s%s" % (mark, title, kind, extra))
    if has_ans:
        ok += 1

print()
print("有完整答案: %d / 24" % ok)
print("hades1 总数:", len(h1))
