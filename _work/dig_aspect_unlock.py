# -*- coding: utf-8 -*-
"""查 AspectsUnlocked 这个 flag 在哪被设置 —— 这才是「形态界面怎么开」的答案。
顺带确认爱神特攻（AphroditeSecondaryTrait）的稀有度倍率是否在库里。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

print("=" * 78)
print("一、AspectsUnlocked 在哪里被设置 / 引用")
print("=" * 78)
for dp, dn, fn in os.walk(SD1):
    for f in sorted(fn):
        if not f.endswith(".lua"):
            continue
        fp = os.path.join(dp, f)
        txt = open(fp, encoding="utf-8", errors="ignore").read()
        if "AspectsUnlocked" not in txt:
            continue
        lines = txt.split("\n")
        for i, l in enumerate(lines):
            if "AspectsUnlocked" in l:
                rel = os.path.relpath(fp, KB)
                print("  %-46s :%-6d %s" % (rel, i + 1, l.strip()[:130]))

print()
print("=" * 78)
print("二、WeaponUpgradeData 的 DefaultGameStateRequirement（形态功能前置）")
print("=" * 78)
fp = os.path.join(SD1, "WeaponUpgradeData.lua")
lines = open(fp, encoding="utf-8", errors="ignore").read().split("\n")
for i in range(0, 12):
    print("  %5d| %s" % (i + 1, lines[i].rstrip()[:150]))

print()
print("=" * 78)
print("三、爱神特攻 AphroditeSecondaryTrait 的 RarityLevels（TraitData.lua）")
print("=" * 78)
TD = os.path.join(SD1, "TraitData.lua")
txt = open(TD, encoding="utf-8", errors="ignore").read()
lines = txt.split("\n")
m = re.search(r'^\s*AphroditeSecondaryTrait\s*=', txt, re.M)
if m:
    ln = txt[:m.start()].count("\n")
    print("  定义 @ TraitData.lua:%d" % (ln + 1))
    depth = 0
    started = False
    for i in range(ln, min(len(lines), ln + 70)):
        s = lines[i]
        print("  %5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > ln:
            break
else:
    print("  未找到 AphroditeSecondaryTrait 定义")
    for i, l in enumerate(lines):
        if "AphroditeSecondary" in l:
            print("   %5d| %s" % (i + 1, l.strip()[:140]))
