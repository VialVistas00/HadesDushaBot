# -*- coding: utf-8 -*-
"""看 ProjectileStaffBall 与 PlayerProjectiles.sjson 里有没有伤害属性/元素标注。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

print("=" * 78)
print("一、ProjectileData_Melinoe.lua: ProjectileStaffBall 完整块")
print("=" * 78)
lines = open(os.path.join(SD2, "ProjectileData_Melinoe.lua"), encoding="utf-8", errors="ignore").read().split("\n")
for target, startln in [("ProjectileStaffBall", 8), ("ProjectileStaffBallCharged", 46)]:
    print("--- %s @ line %d ---" % (target, startln + 1))
    depth = 0
    started = False
    for i in range(startln, min(len(lines), startln + 45)):
        s = lines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > startln:
            break
    print()

print("=" * 78)
print("二、PlayerProjectiles.sjson 里的 StaffBall 条目")
print("=" * 78)
p = os.path.join(KB, "raw", "hades2", "Game", "Projectiles", "PlayerProjectiles.sjson")
print("存在:", os.path.isfile(p))
if os.path.isfile(p):
    txt = open(p, encoding="utf-8", errors="ignore").read()
    ls = txt.split("\n")
    for i, l in enumerate(ls):
        if "StaffBall" in l:
            lo = max(0, i - 3)
            hi = min(len(ls), i + 26)
            print("  ---- line %d ----" % (i + 1))
            for k in range(lo, hi):
                print("  %5d| %s" % (k + 1, ls[k].rstrip()[:140]))
            print()

print("=" * 78)
print("三、PlayerWeapons.sjson 里的 StaffBall 上下文")
print("=" * 78)
p2 = os.path.join(KB, "raw", "hades2", "Game", "Weapons", "PlayerWeapons.sjson")
if os.path.isfile(p2):
    txt = open(p2, encoding="utf-8", errors="ignore").read()
    ls = txt.split("\n")
    for i, l in enumerate(ls):
        if "StaffBall" in l:
            lo = max(0, i - 8)
            hi = min(len(ls), i + 14)
            for k in range(lo, hi):
                print("  %5d| %s" % (k + 1, ls[k].rstrip()[:140]))
            print()
else:
    print("  文件不存在")

print("=" * 78)
print("四、全 hades2 里 DamageType 在 sjson/Game 层的用法（比 lua 层更可能有属性）")
print("=" * 78)
for dp, dn, fn in os.walk(os.path.join(KB, "raw", "hades2", "Game")):
    for f in fn:
        if not f.endswith(".sjson"):
            continue
        fp = os.path.join(dp, f)
        try:
            t = open(fp, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        if "DamageType" in t or "Element" in t:
            print("  %-56s DamageType=%d Element=%d" % (
                os.path.relpath(fp, KB), t.count("DamageType"), t.count("Element")))
