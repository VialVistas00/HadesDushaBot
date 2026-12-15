# -*- coding: utf-8 -*-
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\raw\hades2\Game\Projectiles\PlayerProjectiles.sjson"
lines = open(P, encoding="utf-8", errors="ignore").read().split("\n")
print("PlayerProjectiles.sjson 行数:", len(lines))

TARGETS = ["ProjectileStaffSwing1", "ProjectileStaffSwing2", "ProjectileStaffSwing3",
           "ProjectileSwing5"]
for t in TARGETS:
    print()
    print("=" * 74)
    print("弹体:", t)
    print("=" * 74)
    found = False
    for i, l in enumerate(lines):
        if re.search(r'Name\s*=\s*"' + re.escape(t) + r'"', l):
            found = True
            for k in range(i, min(len(lines), i + 40)):
                s = lines[k]
                if re.search(r'Name|InheritFrom|Damage[^R]|DamageRadius|Range|Type\s*=|NumProjectiles|Interval', s):
                    print("%5d| %s" % (k + 1, s.rstrip()[:140]))
                # 遇到下一个条目就停
                if k > i and re.search(r'^\t\{', s) and k > i + 1:
                    break
            break
    if not found:
        # 可能叫别的名字，模糊找
        cands = [l.strip() for l in lines if "StaffSwing" in l or "Swing5" in l]
        print("  未精确匹配，含 StaffSwing/Swing5 的行:", cands[:6])
