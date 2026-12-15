# -*- coding: utf-8 -*-
"""看清 ManaRestoreDamageBoon 完整块（判断它真是双神还是普通祝福），
以及「破甲暴击」对应哪条 trait。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

lines = open(os.path.join(SD2, "TraitData.lua"), encoding="utf-8", errors="ignore").read().split("\n")

print("=" * 82)
print("一、ManaRestoreDamageBoon 完整块（TraitData.lua:448 起 30 行）")
print("=" * 82)
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tManaRestoreDamageBoon\s*=\s*$", l):
        start = i
        break
if start is not None:
    for i in range(start, min(len(lines), start + 30)):
        print("%5d| %s" % (i + 1, lines[i].rstrip()[:155]))

print()
print("=" * 82)
print("二、这 46 个块里，哪些是「跨神 = 真双神祝福」")
print("=" * 82)
GODS = ["Aphrodite", "Apollo", "Demeter", "Hephaestus", "Hera", "Hestia",
        "Poseidon", "Zeus", "Artemis", "Ares"]
blocks = []
i = 0
while i < len(lines):
    if "OneFromEachSet" in lines[i]:
        name = None
        for k in range(i, max(0, i - 40), -1):
            m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", lines[k])
            if m:
                name = m.group(1); break
        j = i
        depth = 0
        started = False
        body = []
        while j < len(lines) and j < i + 30:
            s = lines[j]
            body.append(s)
            depth += s.count("{") - s.count("}")
            if "{" in s:
                started = True
            if started and depth <= 0 and j > i:
                break
            j += 1
        blocks.append((name, i + 1, "\n".join(body)))
        i = j + 1
        continue
    i += 1

cross = []
for name, ln, body in blocks:
    gods = sorted({g for g in GODS if (g + "WeaponBoon" in body or g + "SpecialBoon" in body
                                       or g + "CastBoon" in body or g + "SprintBoon" in body
                                       or g + "ManaBoon" in body or g + "StatusBoon" in body
                                       or g + "CoreTraits" in body)})
    if len(gods) >= 2:
        cross.append((name, ln, gods))
print("  跨神块 %d 个：" % len(cross))
for name, ln, gods in cross:
    mark = "  ← 含 Hestia+Hera" if ("Hestia" in gods and "Hera" in gods) else ""
    print("    %-32s line %-5d %s%s" % (name, ln, "+".join(gods), mark))

print()
print("=" * 82)
print("三、含 Crit 的 trait（找「破甲暴击」）")
print("=" * 82)
for f in sorted(os.listdir(SD2)):
    if not f.startswith("TraitData") or not f.endswith(".lua"):
        continue
    t = open(os.path.join(SD2, f), encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"^\t([A-Za-z0-9_]*Crit[A-Za-z0-9_]*)\s*=\s*$", t, re.M):
        ln = t[:m.start()].count("\n") + 1
        print("  %-28s %-34s line %d" % (f, m.group(1), ln))

print()
print("=" * 82)
print("四、中文文本里「暴击」且附近有「护甲/破」的条目")
print("=" * 82)
found = 0
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"暴击", t):
        seg = t[max(0, m.start() - 200): m.start() + 200]
        if "护甲" in seg or "破甲" in seg:
            ln = t[:m.start()].count("\n") + 1
            back = t[max(0, m.start() - 400): m.start()]
            idm = list(re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"', back))
            tid = idm[-1].group(1) if idm else "?"
            print("  %-22s:%-6d [%s]" % (f, ln, tid))
            print("       …%s…" % seg.replace("\n", " ")[:220])
            found += 1
            if found >= 8:
                break
    if found >= 8:
        break
if not found:
    print("  （无）")
