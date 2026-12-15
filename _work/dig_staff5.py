# -*- coding: utf-8 -*-
"""最后一跳：hades2 的 ProjectileData 在哪，杖特攻弹体（ProjectileStaffBallCharged）
有没有物理/魔法标注；顺带确认 Elements 系统是不是用户说的「特效」。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

print("=" * 78)
print("一、hades2 Scripts 里所有 Projectile* 文件")
print("=" * 78)
found = 0
for f in sorted(os.listdir(SD2)):
    if "Projectile" in f or "Effect" in f:
        print("  %-44s %d" % (f, os.path.getsize(os.path.join(SD2, f))))
        found += 1
if not found:
    print("  （无）")

print()
print("=" * 78)
print("二、grep ProjectileStaffBallCharged / ProjectileStaff 定义在哪")
print("=" * 78)
for dp, dn, fn in os.walk(os.path.join(KB, "raw", "hades2")):
    for f in fn:
        if not f.endswith((".lua", ".sjson", ".txt")):
            continue
        fp = os.path.join(dp, f)
        try:
            txt = open(fp, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        if "ProjectileStaffBall" in txt:
            n = txt.count("ProjectileStaffBall")
            print("  %-52s %d 处" % (os.path.relpath(fp, KB), n))

print()
print("=" * 78)
print("三、ProjectileData 是否存在，若有则查杖弹体")
print("=" * 78)
cands = []
for dp, dn, fn in os.walk(os.path.join(KB, "raw", "hades2")):
    for f in fn:
        if f.lower().startswith("projectiledata") and f.endswith(".lua"):
            cands.append(os.path.join(dp, f))
print("  ProjectileData 文件:", [os.path.basename(c) for c in cands] or "（无）")
for fp in cands:
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    lines = txt.split("\n")
    print("  --- %s (%d 行) ---" % (os.path.basename(fp), len(lines)))
    for i, l in enumerate(lines):
        if "StaffBall" in l and "=" in l:
            print("    %5d| %s" % (i + 1, l.rstrip()[:140]))

print()
print("=" * 78)
print("四、TraitData_Elementals.lua 的元素种类（用户说的「特效」是不是这个）")
print("=" * 78)
fp = os.path.join(SD2, "TraitData_Elementals.lua")
if os.path.isfile(fp):
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    lines = txt.split("\n")
    for i, l in enumerate(lines):
        if re.match(r"^\t[A-Za-z0-9_]+\s*=\s*$", l):
            print("  %-44s line %d" % (l.strip().rstrip("=").strip(), i + 1))
else:
    print("  文件不存在")
