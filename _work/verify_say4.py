# -*- coding: utf-8 -*-
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

# 所有中文文本合并成一个字典：Id -> (DisplayName, Description, file, line)
INFO = {}
for f in sorted(os.listdir(TXT)):
    p = os.path.join(TXT, f)
    if not os.path.isfile(p):
        continue
    t = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"', t):
        tid = m.group(1)
        if tid in INFO:
            continue
        seg = t[m.start(): m.start() + 800]
        dn = re.search(r'DisplayName\s*=\s*"([^"]*)"', seg)
        ds = re.search(r'Description\s*=\s*"((?:[^"\\]|\\.)*)"', seg)
        if dn:
            INFO[tid] = (dn.group(1), (ds.group(1) if ds else ""), f,
                         t[:m.start()].count("\n") + 1)

TARGETS = [
    "ManaRestoreDamageBoon",
    # Artemis 系暴击
    "InsideCastCritBoon", "HighHealthCritBoon", "CritBonusBoon",
    "TimedCritVulnerabilityBoon", "FocusCritBoon", "SorceryCritBoon",
    # Ares 系暴击
    "MissingHealthCritBoon",
]
print("=" * 82)
print("中文名与描述")
print("=" * 82)
for tid in TARGETS:
    v = INFO.get(tid)
    if not v:
        print("  %-32s （无中文条目）" % tid)
        continue
    nm, ds, f, ln = v
    print("  %-32s = %s" % (tid, nm))
    print("      %s:%d" % (f, ln))
    if ds:
        print("      描述: %s" % ds[:260].replace("\\\\n", " "))

print()
print("=" * 82)
print("查「破甲 / 穿甲 / 护甲」在中文描述里的出现")
print("=" * 82)
for tid, (nm, ds, f, ln) in INFO.items():
    if not ds:
        continue
    if ("护甲" in ds) and ("暴击" in ds or "Crit" in ds):
        print("  %-34s %-18s %s:%d" % (tid, nm, f, ln))
        print("      %s" % ds[:220].replace("\\n", " "))

print()
print("=" * 82)
print("ManaRestoreDamageBoon 的配对组里都有什么（HeraLinkTraits / HestiaCoreTraits）")
print("=" * 82)
t = open(os.path.join(SD2, "TraitData.lua"), encoding="utf-8", errors="ignore").read()
lines = t.split("\n")
for gname in ["HeraLinkTraits", "HestiaCoreTraits"]:
    for i, l in enumerate(lines):
        if re.match(r"^\t" + gname + r"\s*=", l):
            print("  %s:" % gname)
            for k in range(i, min(len(lines), i + 6)):
                print("  %5d| %s" % (k + 1, lines[k].rstrip()[:170]))
            break
