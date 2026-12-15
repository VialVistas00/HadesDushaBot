# -*- coding: utf-8 -*-
"""找 Hades I 里「对护甲敌人伤害倍率」的机制，以及和暴击连起来的祝福。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

print("=" * 82)
print("一、TraitData.lua 里所有「Armor + Damage/Multiplier」组合")
print("=" * 82)
p = os.path.join(SD1, "TraitData.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
cur = None
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m:
        cur = m.group(1)
        continue
    if re.search(r"Armor", l) and re.search(r"Damage|Multiplier|Penetration|Peneration|Break", l):
        if "SFX" in l or "Armored =" in l:
            continue
        print("  %-34s line %-6d %s" % (cur, i + 1, l.strip()[:130]))

print()
print("=" * 82)
print("二、所有含 Armor 的 trait 名（去重）")
print("=" * 82)
names = set()
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]*Armor[A-Za-z0-9_]*)\s*=\s*$", l)
    if m:
        names.add((m.group(1), i + 1))
for n, ln in sorted(names, key=lambda x: x[1]):
    print("  %-40s line %d" % (n, ln))

print()
print("=" * 82)
print("三、这些 trait 的中文名/描述")
print("=" * 82)
INFO = {}
for f in sorted(os.listdir(TXT)):
    fp = os.path.join(TXT, f)
    if not os.path.isfile(fp):
        continue
    t = open(fp, encoding="utf-8", errors="ignore").read()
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

for n, ln in sorted(names, key=lambda x: x[1]):
    v = INFO.get(n)
    if not v:
        continue
    nm, ds, f, fl = v
    print("  %-38s = %-16s %s:%d" % (n, nm, f, fl))
    if ds:
        print("      %s" % ds[:200].replace("\\\\n", " "))

print()
print("=" * 82)
print("四、hades1 中文描述里出现「护甲」的所有条目")
print("=" * 82)
cnt = 0
for tid, (nm, ds, f, ln) in INFO.items():
    if not ds or "护甲" not in ds:
        continue
    cnt += 1
    print("  %-34s %-16s %s:%d" % (tid, nm, f, ln))
    print("      %s" % ds[:220].replace("\\n", " "))
print("  —— 共 %d 条" % cnt)
