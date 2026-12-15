# -*- coding: utf-8 -*-
"""找 hades2 玩家武器的真实命名，以及「物理/魔法」到底对应哪个字段。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
WD = os.path.join(SD2, "WeaponData.lua")
wtxt = open(WD, encoding="utf-8", errors="ignore").read()
wlines = wtxt.split("\n")

print("=" * 78)
print("一、WeaponData.lua 顶层键（第 2 层缩进的 xxx = ）")
print("=" * 78)
tops = []
for i, l in enumerate(wlines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m:
        tops.append((m.group(1), i + 1))
print("共 %d 个顶层键" % len(tops))
for n, ln in tops:
    print("  %-44s line %d" % (n, ln))

print()
print("=" * 78)
print("二、Scripts 里所有 WeaponData_*.lua 文件")
print("=" * 78)
for f in sorted(os.listdir(SD2)):
    if f.startswith("WeaponData") and f.endswith(".lua"):
        print("  %-42s %d" % (f, os.path.getsize(os.path.join(SD2, f))))

print()
print("=" * 78)
print("三、找「物理 / 魔法 / 元素」相关字段名")
print("=" * 78)
for pat in ["Physical", "Magical", "Magic", "Element", "DamageClass",
            "DamageSource", "IsSpell", "Spell", "Elemental"]:
    total = 0
    files = []
    for f in os.listdir(SD2):
        fp = os.path.join(SD2, f)
        if not os.path.isfile(fp) or not f.endswith(".lua"):
            continue
        t = open(fp, encoding="utf-8", errors="ignore").read()
        n = t.count(pat)
        if n:
            total += n
            files.append((n, f))
    files.sort(reverse=True)
    print("  %-14s 共 %4d 次  主要文件: %s" % (pat, total,
          ", ".join("%s(%d)" % (f, n) for n, f in files[:3]) or "-"))
