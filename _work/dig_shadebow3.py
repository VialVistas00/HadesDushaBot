# -*- coding: utf-8 -*-
"""继续追：ShadeBowRanged 的箭数到底哪来的。
检查 WeaponData.lua 的默认层、继承机制，以及同类弓箭武器的写法对比。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
WP = os.path.join(SD1, "WeaponData.lua")
txt = open(WP, encoding="utf-8", errors="ignore").read()
lines = txt.split("\n")
print("WeaponData.lua 总行数:", len(lines))

print()
print("=" * 78)
print("一、文件头部结构（含全局默认值？）")
print("=" * 78)
for i in range(0, min(60, len(lines))):
    print("%5d| %s" % (i + 1, lines[i].rstrip()[:160]))

print()
print("=" * 78)
print("二、grep NumProjectiles / Projectile = 的分布")
print("=" * 78)
for pat in [r"NumProjectiles", r"^\s*Projectile\s*=", r"InheritFrom", r"ProjectileAngle"]:
    ms = list(re.finditer(pat, txt, re.M))
    print("  %-22s %d 处" % (pat, len(ms)))
    for m in ms[:8]:
        ln = txt[:m.start()].count("\n") + 1
        print("       line %d: %s" % (ln, lines[ln - 1].strip()[:130]))

print()
print("=" * 78)
print("三、ShadeBowRanged 附近 60 行（看它前后是谁，有没有父级默认）")
print("=" * 78)
start = None
for i, l in enumerate(lines):
    if re.match(r"^\s*ShadeBowRanged\s*=\s*$", l):
        start = i
        break
if start is not None:
    for i in range(max(0, start - 25), min(len(lines), start + 62)):
        print("%5d| %s" % (i + 1, lines[i].rstrip()[:160]))

print()
print("=" * 78)
print("四、玩家弓 / 其它弓箭武器的武器定义（对比基准）")
print("=" * 78)
for name in ["BowAttack", "ShadeBow", "EnemyBow", "ExaltedBow"]:
    for i, l in enumerate(lines):
        if re.match(r"^\s*" + name + r"\w*\s*=\s*$", l):
            print("--- %s @ line %d ---" % (l.strip().rstrip("=").strip(), i + 1))
            for k in range(i, min(len(lines), i + 30)):
                print("%5d| %s" % (k + 1, lines[k].rstrip()[:150]))
            print()
            break
