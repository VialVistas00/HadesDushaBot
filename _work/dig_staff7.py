# -*- coding: utf-8 -*-
"""ProjectileStaffBall 完整条目 + 父级 1_BaseDamagingProjectile 的伤害字段。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
P = os.path.join(KB, "raw", "hades2", "Game", "Projectiles", "PlayerProjectiles.sjson")
lines = open(P, encoding="utf-8", errors="ignore").read().split("\n")

print("=" * 78)
print("一、ProjectileStaffBall 完整条目")
print("=" * 78)
for i, l in enumerate(lines):
    if 'Name = "ProjectileStaffBall"' in l:
        for k in range(max(0, i - 1), min(len(lines), i + 62)):
            print("%5d| %s" % (k + 1, lines[k].rstrip()[:150]))
        break

print()
print("=" * 78)
print("二、ProjectileStaffBallCharged 完整条目")
print("=" * 78)
for i, l in enumerate(lines):
    if 'Name = "ProjectileStaffBallCharged"' in l:
        for k in range(max(0, i - 1), min(len(lines), i + 45)):
            print("%5d| %s" % (k + 1, lines[k].rstrip()[:150]))
        break

print()
print("=" * 78)
print("三、父级 1_BaseDamagingProjectile 定义（全 sjson 搜）")
print("=" * 78)
for dp, dn, fn in os.walk(os.path.join(KB, "raw", "hades2", "Game")):
    for f in fn:
        if not f.endswith(".sjson"):
            continue
        fp = os.path.join(dp, f)
        t = open(fp, encoding="utf-8", errors="ignore").read()
        if 'Name = "1_BaseDamagingProjectile"' not in t:
            continue
        ls = t.split("\n")
        for i, l in enumerate(ls):
            if 'Name = "1_BaseDamagingProjectile"' in l:
                print("--- %s line %d ---" % (os.path.relpath(fp, KB), i + 1))
                for k in range(i, min(len(ls), i + 45)):
                    print("%5d| %s" % (k + 1, ls[k].rstrip()[:150]))
                break

print()
print("=" * 78)
print("四、PlayerProjectiles.sjson 里出现过的「伤害属性」类字段名")
print("=" * 78)
t = "\n".join(lines)
for pat in ["DamageType", "Element", "Magical", "Physical", "DamageClass", "DamageSource"]:
    ms = list(re.finditer(pat, t))
    print("  %-14s %d 处" % (pat, len(ms)))
    for m in ms[:3]:
        ln = t[:m.start()].count("\n") + 1
        print("       line %d: %s" % (ln, lines[ln - 1].strip()[:120]))
