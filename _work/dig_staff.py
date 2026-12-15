# -*- coding: utf-8 -*-
"""追 hades2 女巫之杖（杖1）特攻的伤害类型。
必须追到实际武器定义里的 DamageType，不能看到字段就下结论。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

print("=" * 78)
print("一、DamageType 在 hades2 Scripts 的分布")
print("=" * 78)
cnt = []
for f in sorted(os.listdir(SD2)):
    fp = os.path.join(SD2, f)
    if not os.path.isfile(fp) or not f.endswith(".lua"):
        continue
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    n = txt.count("DamageType")
    if n:
        cnt.append((n, f))
cnt.sort(reverse=True)
for n, f in cnt[:12]:
    print("  %-40s %d" % (f, n))

print()
print("=" * 78)
print("二、DamageType 的取值集合（看有哪些类型）")
print("=" * 78)
vals = {}
for f in os.listdir(SD2):
    fp = os.path.join(SD2, f)
    if not os.path.isfile(fp) or not f.endswith(".lua"):
        continue
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'DamageType\s*=\s*"([^"]+)"', txt):
        vals.setdefault(m.group(1), []).append(f)
for v, fs in sorted(vals.items(), key=lambda x: -len(x[1])):
    print("  %-16s %3d 次  例:%s" % (v, len(fs), fs[0]))

print()
print("=" * 78)
print("三、WeaponData.lua 里的 Staff 武器定义名")
print("=" * 78)
WD = os.path.join(SD2, "WeaponData.lua")
wtxt = open(WD, encoding="utf-8", errors="ignore").read()
wlines = wtxt.split("\n")
names = []
for i, l in enumerate(wlines):
    m = re.match(r"^\t([A-Za-z0-9_]*Staff[A-Za-z0-9_]*)\s*=\s*$", l)
    if m:
        names.append((m.group(1), i + 1))
for n, ln in names:
    print("  %-40s line %d" % (n, ln))
print("  合计:", len(names))

print()
print("=" * 78)
print("四、PlayerStaff / WeaponStaff 主定义块（找 Special 与 DamageType）")
print("=" * 78)
for target in ["PlayerStaff", "WeaponStaff", "StaffWeapon", "StaffSpecial"]:
    m = re.search(r"^\t" + target + r"\s*=\s*$", wtxt, re.M)
    if not m:
        continue
    ln = wtxt[:m.start()].count("\n")
    print("--- %s @ line %d ---" % (target, ln + 1))
    depth = 0
    started = False
    for i in range(ln, min(len(wlines), ln + 55)):
        s = wlines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > ln:
            break
    print()
