# -*- coding: utf-8 -*-
"""提取 hades2 双重祝福的前置结构（OneFromEachSet），看能否成表。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

for fname in ["TraitData.lua", "TraitData_Talent.lua"]:
    p = os.path.join(SD2, fname)
    if not os.path.isfile(p):
        continue
    lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
    print("=" * 80)
    print("%s（%d 行）里的 OneFromEachSet / IsDuoBoon" % (fname, len(lines)))
    print("=" * 80)

    # 找每个顶层条目名，并判断块内是否有 OneFromEachSet / IsDuoBoon
    cur = None
    cur_ln = 0
    found = []
    depth = 0
    for i, l in enumerate(lines):
        m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
        if m:
            cur = m.group(1)
            cur_ln = i + 1
            depth = 0
            continue
        if cur is None:
            continue
        depth += l.count("{") - l.count("}")
        if "OneFromEachSet" in l:
            found.append((cur, cur_ln, i + 1, "OneFromEachSet"))
        elif "IsDuoBoon = true" in l or "IsDuoBoon =true" in l:
            found.append((cur, cur_ln, i + 1, "IsDuoBoon"))
        if depth < 0:
            cur = None

    print("  命中 %d 处：" % len(found))
    for name, dl, li, kind in found[:40]:
        print("    %-38s 定义:%-5d 标记:%-5d %s" % (name, dl, li, kind))

print()
print("=" * 80)
print("OneFromEachSet 完整样本（挑一个带注释的上下文）")
print("=" * 80)
p = os.path.join(SD2, "TraitData.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
# 打印第一处 OneFromEachSet 前 30 行，含所属条目
for i, l in enumerate(lines):
    if "OneFromEachSet" in l:
        lo = max(0, i - 28)
        for k in range(lo, min(len(lines), i + 12)):
            print("%5d| %s" % (k + 1, lines[k].rstrip()[:140]))
        break
