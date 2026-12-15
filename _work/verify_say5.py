# -*- coding: utf-8 -*-
"""1) HighHealthCritBoon（第一滴血）的具体数值
2) 炉火 Hestia 的全部双神配对（含引用形式）
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

print("=" * 82)
print("一、HighHealthCritBoon（第一滴血）完整定义")
print("=" * 82)
p = os.path.join(SD2, "TraitData_Artemis.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tHighHealthCritBoon\s*=\s*$", l):
        start = i
        break
if start is not None:
    depth = 0
    started = False
    for i in range(start, min(len(lines), start + 60)):
        s = lines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > start:
            break

print()
print("=" * 82)
print("二、炉火 Hestia 的全部双神配对（含 LinkedTraitData 引用形式）")
print("=" * 82)
td = open(os.path.join(SD2, "TraitData.lua"), encoding="utf-8", errors="ignore").read()
tl = td.split("\n")

# 先建 组名 -> 包含的神
group_god = {}
for i, l in enumerate(tl):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*\{([^}]*)\}", l)
    if not m:
        continue
    gname, body = m.group(1), m.group(2)
    gods = set()
    for g in ["Aphrodite", "Apollo", "Demeter", "Hephaestus", "Hera", "Hestia",
              "Poseidon", "Zeus", "Artemis", "Ares"]:
        if g + "WeaponBoon" in body or g + "SpecialBoon" in body or g + "CastBoon" in body \
           or g + "SprintBoon" in body or g + "ManaBoon" in body or g + "StatusBoon" in body:
            gods.add(g)
        elif re.search(g + r"\w*Traits", body) or re.search(g + r"\w*Boon", body):
            gods.add(g)
    if gods:
        group_god[gname] = gods

# 遍历 OneFromEachSet 块，收集所有组名/boon
i = 0
rows = []
while i < len(tl):
    if "OneFromEachSet" in tl[i]:
        name = None
        for k in range(i, max(0, i - 40), -1):
            m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", tl[k])
            if m:
                name = m.group(1); break
        j = i
        depth = 0
        started = False
        body = []
        while j < len(tl) and j < i + 30:
            s = tl[j]
            body.append(s)
            depth += s.count("{") - s.count("}")
            if "{" in s:
                started = True
            if started and depth <= 0 and j > i:
                break
            j += 1
        btxt = "\n".join(body)
        gods = set()
        for gname, gs in group_god.items():
            if gname in btxt:
                gods |= gs
        for g in ["Aphrodite", "Apollo", "Demeter", "Hephaestus", "Hera", "Hestia",
                  "Poseidon", "Zeus", "Artemis", "Ares"]:
            if g + "WeaponBoon" in btxt or g + "SpecialBoon" in btxt or g + "CastBoon" in btxt \
               or g + "SprintBoon" in btxt or g + "ManaBoon" in btxt:
                gods.add(g)
        if "Hestia" in gods and len(gods) >= 2:
            rows.append((name, i + 1, sorted(gods)))
        i = j + 1
        continue
    i += 1

print("  Hestia 参与的双神祝福 %d 条：" % len(rows))
for name, ln, gods in rows:
    print("    %-32s line %-5d %s" % (name, ln, "+".join(gods)))
