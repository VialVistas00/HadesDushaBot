# -*- coding: utf-8 -*-
"""查杖1普通攻击的伤害数值（bot 18:48 说"按标识符取不到那段数字"）。
WeaponStaffSwing 是武器侧定义，真伤害在 Game/Weapons/PlayerWeapons.sjson 或 ProjectileData。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
print("=" * 78)
print("一、PlayerWeapons.sjson 里 StaffSwing 相关条目")
print("=" * 78)
P = os.path.join(KB, "raw", "hades2", "Game", "Weapons", "PlayerWeapons.sjson")
print("存在:", os.path.isfile(P))
if os.path.isfile(P):
    t = open(P, encoding="utf-8", errors="ignore").read()
    ls = t.split("\n")
    for i, l in enumerate(ls):
        if re.search(r'Name\s*=\s*"WeaponStaffSwing', l):
            print("  ---- line %d: %s ----" % (i + 1, l.strip()))
            for k in range(i, min(len(ls), i + 26)):
                s = ls[k]
                if re.search(r'Name|Damage|InheritFrom|WeaponName|Projectile|Cost|Cooldown', s):
                    print("  %5d| %s" % (k + 1, s.rstrip()[:140]))
            print()

print("=" * 78)
print("二、Scripts/WeaponData_Staff.lua 的 WeaponStaffSwing 里有没有 Damage")
print("=" * 78)
fp = os.path.join(KB, "raw", "hades2", "Scripts", "WeaponData_Staff.lua")
lines = open(fp, encoding="utf-8", errors="ignore").read().split("\n")
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tWeaponStaffSwing\s*=\s*$", l):
        start = i
        break
if start is not None:
    depth = 0
    started = False
    hit = False
    for i in range(start, min(len(lines), start + 110)):
        s = lines[i]
        if re.search(r'Damage|InheritFrom|Projectile|Cooldown|WeaponName', s):
            print("%5d| %s" % (i + 1, s.rstrip()[:150]))
            hit = True
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > start:
            break
    if not hit:
        print("  （块内无 Damage/Projectile 字段 —— 说明伤害在别处）")

print()
print("=" * 78)
print("三、全 hades2 搜 WeaponStaffSwing 的定义位置")
print("=" * 78)
for dp, dn, fn in os.walk(os.path.join(KB, "raw", "hades2")):
    for f in fn:
        if not f.endswith((".lua", ".sjson")):
            continue
        fp2 = os.path.join(dp, f)
        try:
            t2 = open(fp2, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        n = t2.count("WeaponStaffSwing")
        if n:
            print("  %-56s %d 处" % (os.path.relpath(fp2, KB), n))
