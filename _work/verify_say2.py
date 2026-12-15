# -*- coding: utf-8 -*-
"""1) ManaRestoreDamageBoon 是否就是炉火×赫拉的双神祝福（含中文名/效果）
2) 「破甲暴击」到底是什么 —— LootData.lua 只有 2070 行，:3946 是假引用
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

print("=" * 82)
print("一、ManaRestoreDamageBoon 完整定义（TraitData.lua:450）")
print("=" * 82)
lines = open(os.path.join(SD2, "TraitData.lua"), encoding="utf-8", errors="ignore").read().split("\n")
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tManaRestoreDamageBoon\s*=\s*$", l):
        start = i
        break
if start is not None:
    depth = 0
    started = False
    for i in range(max(0, start - 2), min(len(lines), start + 40)):
        s = lines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > start:
            break

print()
print("  中文名与描述：")
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'Id\s*=\s*"ManaRestoreDamageBoon"\s*\n\s*DisplayName\s*=\s*"([^"]*)"'
                         r'(?:\s*\n\s*Description\s*=\s*"((?:[^"\\]|\\.)*)")?', t):
        ln = t[:m.start()].count("\n") + 1
        print("    %-24s:%-6d %s" % (f, ln, m.group(1)))
        if m.group(2):
            print("      描述: %s" % m.group(2)[:300])

print()
print("=" * 82)
print("二、Hestia 系的所有祝福中文名（找可能的「破甲」）")
print("=" * 82)
hestia = []
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]*(?:Hestia|Burn)[A-Za-z0-9_]*)"\s*\n\s*DisplayName\s*=\s*"([^"]*)"', t):
        ln = t[:m.start()].count("\n") + 1
        hestia.append((f, ln, m.group(1), m.group(2)))
for f, ln, tid, nm in hestia[:30]:
    print("  %-34s %-16s %s" % (tid, nm, "(%s:%d)" % (f, ln)))

print()
print("=" * 82)
print("三、「破甲 / 护甲 / 暴击」相关标识符")
print("=" * 82)
PATS = [r"\w*Armor\w*", r"\w*Crit\w*", r"\w*Penetrat\w*", r"\w*Pierce\w*"]
seen = set()
for f in sorted(os.listdir(SD2)):
    if not f.startswith("TraitData") or not f.endswith(".lua"):
        continue
    p = os.path.join(SD2, f)
    t = open(p, encoding="utf-8", errors="ignore").read()
    for pat in PATS:
        for m in list(re.finditer(r"^\t(" + pat[3:-2] + r")\s*=\s*$", t, re.M))[:6]:
            k = (f, m.group(1))
            if k in seen:
                continue
            seen.add(k)
            ln = t[:m.start()].count("\n") + 1
            print("  %-24s %-38s line %d" % (f, m.group(1), ln))

print()
print("=" * 82)
print("四、中文文本里含「暴击」且含「护甲 / 破」的条目")
print("=" * 82)
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for m in list(re.finditer(r"暴击", t))[:40]:
        seg = t[max(0, m.start() - 150): m.start() + 150]
        if ("护甲" in seg) or ("破" in seg) or ("Armor" in seg):
            ln = t[:m.start()].count("\n") + 1
            back = t[max(0, m.start() - 400): m.start()]
            idm = list(re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"', back))
            tid = idm[-1].group(1) if idm else "?"
            print("  %-22s:%-6d [%s] …%s…" % (f, ln, tid, seg.replace("\n", " ")[:200]))
