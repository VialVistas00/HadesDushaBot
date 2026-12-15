# -*- coding: utf-8 -*-
"""CriticalBufferMultiplierTrait（破甲暴击）完整定义与数值，确认所属神。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

lines = open(os.path.join(SD1, "TraitData.lua"), encoding="utf-8", errors="ignore").read().split("\n")
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tCriticalBufferMultiplierTrait\s*=\s*$", l):
        start = i
        break
print("=" * 84)
print("一、CriticalBufferMultiplierTrait 完整定义")
print("=" * 84)
if start is not None:
    depth = 0
    started = False
    for i in range(max(0, start - 3), min(len(lines), start + 60)):
        s = lines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:155))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > start:
            break
else:
    print("  未找到")

print()
print("=" * 84)
print("二、上下文 30 行（看它和哪些 Artemis 祝福挨着）")
print("=" * 84)
if start is not None:
    for i in range(max(0, start - 30), min(len(lines), start + 5)):
        print("%5d| %s" % (i + 1, lines[i].rstrip()[:130]))

print()
print("=" * 84)
print("三、中文原始描述（Keywords 展开前后）")
print("=" * 84)
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'Id\s*=\s*"CriticalBufferMultiplierTrait"\s*\n\s*DisplayName\s*=\s*"([^"]*)"'
                         r'(?:\s*\n\s*Description\s*=\s*"((?:[^"\\]|\\.)*)")?', t):
        ln = t[:m.start()].count("\n") + 1
        print("  %s:%d" % (f, ln))
        print("  DisplayName = %s" % m.group(1))
        if m.group(2):
            print("  Description = %s" % m.group(2))

print()
print("=" * 84)
print("四、Keywords.Crit / Keywords.Armor 的中文映射")
print("=" * 84)
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for kid in ["Crit", "Armor"]:
        for m in re.finditer(r'Id\s*=\s*"' + kid + r'"\s*\n\s*DisplayName\s*=\s*"([^"]*)"'
                             r'(?:\s*\n\s*Description\s*=\s*"((?:[^"\\]|\\.)*)")?', t):
            ln = t[:m.start()].count("\n") + 1
            print("  %-24s = %-10s %s:%d" % (kid, m.group(1), f, ln))
            if m.group(2):
                print("       %s" % m.group(2)[:140])
