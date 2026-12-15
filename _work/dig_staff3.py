# -*- coding: utf-8 -*-
"""WeaponData_Staff.lua：杖1 特攻到底标了什么伤害属性。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
SF = os.path.join(SD2, "WeaponData_Staff.lua")
txt = open(SF, encoding="utf-8", errors="ignore").read()
lines = txt.split("\n")
print("WeaponData_Staff.lua 总行数:", len(lines))

print()
print("=" * 78)
print("一、顶层键")
print("=" * 78)
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m:
        print("  %-46s line %d" % (m.group(1), i + 1))

print()
print("=" * 78)
print("二、Physical / Magical 出现的行（含上下文）")
print("=" * 78)
for i, l in enumerate(lines):
    if re.search(r"Physical|Magical", l):
        lo = max(0, i - 1)
        hi = min(len(lines), i + 2)
        print("  ---- 命中 line %d ----" % (i + 1))
        for k in range(lo, hi):
            print("  %5d| %s" % (k + 1, lines[k].rstrip()[:150]))

print()
print("=" * 78)
print("三、Special 相关定义块")
print("=" * 78)
for i, l in enumerate(lines):
    if re.search(r"Special", l) and "=" in l and l.strip().endswith("="):
        print("  --- line %d: %s ---" % (i + 1, l.strip()))
        depth = 0
        started = False
        for k in range(i, min(len(lines), i + 45)):
            s = lines[k]
            print("  %5d| %s" % (k + 1, s.rstrip()[:150]))
            depth += s.count("{") - s.count("}")
            if "{" in s:
                started = True
            if started and depth <= 0 and k > i:
                break
        print()
