# -*- coding: utf-8 -*-
"""Hades I 里所有 Crit 相关 trait + 中文描述，确认有没有「暴击对护甲敌人更高伤害」。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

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

print("=" * 84)
print("一、TraitData.lua 里所有含 Crit 的 trait 名")
print("=" * 84)
p = os.path.join(SD1, "TraitData.lua")
t = open(p, encoding="utf-8", errors="ignore").read()
names = []
for m in re.finditer(r"^\t([A-Za-z0-9_]*Crit[A-Za-z0-9_]*)\s*=\s*$", t, re.M):
    ln = t[:m.start()].count("\n") + 1
    names.append((m.group(1), ln))
for n, ln in names:
    v = INFO.get(n)
    nm = v[0] if v else "（无中文名）"
    print("  %-42s line %-6d %s" % (n, ln, nm))

print()
print("=" * 84)
print("二、这些 trait 的中文描述（看哪条提到护甲）")
print("=" * 84)
for n, ln in names:
    v = INFO.get(n)
    if not v:
        continue
    nm, ds, f, fl = v
    has_armor = ("护甲" in ds) or ("Armor" in ds)
    mark = "  ★含护甲" if has_armor else ""
    print("  %-38s = %s%s" % (n, nm, mark))
    if ds:
        print("      %s" % ds[:230].replace("\\\\n", " "))

print()
print("=" * 84)
print("三、中文描述里同时含「暴击」与「护甲」的所有 hades1 条目（全文本搜）")
print("=" * 84)
cnt = 0
for tid, (nm, ds, f, ln) in INFO.items():
    if not ds:
        continue
    if "暴击" in ds and "护甲" in ds:
        print("  %-38s %-16s %s:%d" % (tid, nm, f, ln))
        print("      %s" % ds[:260].replace("\\n", " "))
        cnt += 1
print("  —— 共 %d 条" % cnt)
if cnt == 0:
    print("  （Hades I 里没有任何条目在描述中同时提到「暴击」和「护甲」）")

print()
print("=" * 84)
print("四、Artemis 全部 8 条祝福的中文名与描述")
print("=" * 84)
ART = ["ArtemisWeaponTrait", "ArtemisSecondaryTrait", "ArtemisRangedTrait",
       "ArtemisRushTrait", "ArtemisCriticalTrait", "ArtemisShoutTrait",
       "ArtemisShoutBuffTrait", "ArtemisBonusProjectileTrait"]
for a in ART:
    v = INFO.get(a)
    if not v:
        print("  %-32s （无中文）" % a)
        continue
    nm, ds, f, fl = v
    print("  %-32s = %-14s %s:%d" % (a, nm, f, fl))
    if ds:
        print("      %s" % ds[:200].replace("\\\\n", " "))
