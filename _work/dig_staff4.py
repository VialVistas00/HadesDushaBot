# -*- coding: utf-8 -*-
"""WeaponStaffBolt（杖特攻）完整定义 + Axe 的 Physical 用法对比。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

print("=" * 78)
print("一、WeaponStaffBolt（杖特攻弹体）完整定义")
print("=" * 78)
lines = open(os.path.join(SD2, "WeaponData_Staff.lua"), encoding="utf-8", errors="ignore").read().split("\n")
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tWeaponStaffBolt\s*=\s*$", l):
        start = i
        break
if start is not None:
    depth = 0
    started = False
    for i in range(start, min(len(lines), start + 50)):
        s = lines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > start:
            break

print()
print("=" * 78)
print("二、WeaponStaffBall（可能是 Omega/魔球）的关键字段")
print("=" * 78)
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tWeaponStaffBall\s*=\s*$", l):
        start = i
        break
if start is not None:
    for i in range(start, min(len(lines), start + 40)):
        s = lines[i]
        if re.search(r"Damage|DamageType|Projectile|Special|Omega|Magical|Physical|Element", s):
            print("%5d| %s" % (i + 1, s.rstrip()[:150]))

print()
print("=" * 78)
print("三、WeaponData_Axe.lua 里 Physical 的用法（对比：剑姬战斧有标）")
print("=" * 78)
ax = open(os.path.join(SD2, "WeaponData_Axe.lua"), encoding="utf-8", errors="ignore").read()
al = ax.split("\n")
for i, l in enumerate(al):
    if "Physical" in l:
        lo = max(0, i - 6)
        hi = min(len(al), i + 4)
        print("  ---- Axe line %d ----" % (i + 1))
        for k in range(lo, hi):
            print("  %5d| %s" % (k + 1, al[k].rstrip()[:150]))
        print()

print("=" * 78)
print("四、WeaponData_Dagger.lua 里 Magical 的用法")
print("=" * 78)
dg = open(os.path.join(SD2, "WeaponData_Dagger.lua"), encoding="utf-8", errors="ignore").read()
dl = dg.split("\n")
for i, l in enumerate(dl):
    if "Magical" in l:
        lo = max(0, i - 5)
        hi = min(len(dl), i + 4)
        print("  ---- Dagger line %d ----" % (i + 1))
        for k in range(lo, hi):
            print("  %5d| %s" % (k + 1, dl[k].rstrip()[:150]))
        print()
