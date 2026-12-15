# -*- coding: utf-8 -*-
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
fp = os.path.join(SD2, "TraitData_Talent.lua")
lines = open(fp, encoding="utf-8", errors="ignore").read().split("\n")
print("TraitData_Talent.lua 行数:", len(lines))

print()
print("=" * 78)
print("一、含 DuoBoon 的行 + 上下文")
print("=" * 78)
shown = 0
for i, l in enumerate(lines):
    if "DuoBoon" in l:
        print("  ---- line %d ----" % (i + 1))
        for k in range(max(0, i - 4), min(len(lines), i + 22)):
            print("  %5d| %s" % (k + 1, lines[k].rstrip()[:145]))
        print()
        shown += 1
        if shown >= 3:
            break

print("=" * 78)
print("二、TraitData.lua 里 IsDuoBoon 的条目名（找有哪些双重祝福）")
print("=" * 78)
fp2 = os.path.join(SD2, "TraitData.lua")
t2 = open(fp2, encoding="utf-8", errors="ignore").read()
ls2 = t2.split("\n")
named = []
for i, l in enumerate(ls2):
    if "IsDuoBoon" in l and "true" in l:
        # 往上找定义名
        for k in range(i, max(0, i - 40), -1):
            m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", ls2[k])
            if m:
                named.append((m.group(1), k + 1, i + 1))
                break
print("找到 %d 个双重祝福条目" % len(named))
for n, dl, li in named[:20]:
    print("  %-44s 定义 line %d / IsDuoBoon line %d" % (n, dl, li))
