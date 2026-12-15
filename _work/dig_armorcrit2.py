# -*- coding: utf-8 -*-
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

lines = open(os.path.join(SD1, "TraitData.lua"), encoding="utf-8", errors="ignore").read().split("\n")

def show(name, span=45):
    start = None
    for i, l in enumerate(lines):
        if re.match(r"^\t" + re.escape(name) + r"\s*=\s*$", l):
            start = i
            break
    if start is None:
        print("  未找到定义:", name)
        return
    print("--- %s @ line %d ---" % (name, start + 1))
    for i in range(start, min(len(lines), start + span)):
        print("%5d| %s" % (i + 1, lines[i].rstrip()[:150]))
    print()

for n in ["DirectionalArmorTrait", "ArtemisCriticalTrait"]:
    show(n)

print("=" * 82)
print("中文名与描述")
print("=" * 82)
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
        seg = t[m.start(): m.start() + 900]
        dn = re.search(r'DisplayName\s*=\s*"([^"]*)"', seg)
        ds = re.search(r'Description\s*=\s*"((?:[^"\\]|\\.)*)"', seg)
        if dn:
            INFO[tid] = (dn.group(1), (ds.group(1) if ds else ""), f,
                         t[:m.start()].count("\n") + 1)

for tid in ["DirectionalArmorTrait", "ArtemisCriticalTrait", "ArtemisWeaponTrait",
            "TemporaryArmorDamageTrait", "ArmorBreakTrait", "BreakArmorTrait"]:
    v = INFO.get(tid)
    if not v:
        print("  %-30s （无中文条目）" % tid)
        continue
    nm, ds, f, ln = v
    print("  %-30s = %s  (%s:%d)" % (tid, nm, f, ln))
    if ds:
        print("      描述: %s" % ds[:300].replace("\\\\n", " "))

print()
print("=" * 82)
print("中文描述里同时含「暴击」和「护甲」的 hades1 条目")
print("=" * 82)
n = 0
for tid, (nm, ds, f, ln) in INFO.items():
    if not ds:
        continue
    if "暴击" in ds and ("护甲" in ds or "甲" in ds):
        print("  %-32s %-16s %s:%d" % (tid, nm, f, ln))
        print("      %s" % ds[:280].replace("\\n", " "))
        n += 1
if not n:
    print("  （无）")
