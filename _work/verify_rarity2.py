# -*- coding: utf-8 -*-
"""找 RarityLevels 的应用点：BaseValue 会不会被稀有度倍率乘。
以及 DuplicateMultiplier 的定义。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

print("=" * 84)
print("一、DuplicateMultiplier 全仓搜索")
print("=" * 84)
found = 0
for dp, dn, fn in os.walk(os.path.join(KB, "raw", "hades1")):
    for f in fn:
        if not f.endswith((".lua", ".sjson")):
            continue
        p = os.path.join(dp, f)
        try:
            txt = open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for m in re.finditer(r"DuplicateMultiplier\s*[=:]", txt):
            ln = txt[:m.start()].count("\n") + 1
            line = txt.split("\n")[ln - 1].strip()
            print("  %-34s:%-6d %s" % (os.path.basename(p), ln, line[:130]))
            found += 1
            if found > 12:
                break
        if found > 12:
            break
    if found > 12:
        break
if not found:
    print("  （未找到赋值，可能是引擎常量或全局）")

print()
print("=" * 84)
print("二、RarityLevels 被读取的位置（MinMultiplier / MaxMultiplier 消费点）")
print("=" * 84)
n = 0
for f in ["TraitScripts.lua", "Combat.lua", "TraitLogic.lua", "LootData.lua",
          "LootLogic.lua", "MarketLogic.lua", "WeaponUpgradeScripts.lua"]:
    p = os.path.join(SD1, f)
    if not os.path.isfile(p):
        continue
    txt = open(p, encoding="utf-8", errors="ignore").read()
    ls = txt.split("\n")
    for i, l in enumerate(ls):
        if re.search(r"MinMultiplier|MaxMultiplier", l):
            print("  %-24s:%-6d %s" % (f, i + 1, l.strip()[:135]))
            n += 1
            if n > 24:
                break
    if n > 24:
        break

print()
print("=" * 84)
print("三、TraitScripts.lua 里 Rarity 相关的函数")
print("=" * 84)
p = os.path.join(SD1, "TraitScripts.lua")
txt = open(p, encoding="utf-8", errors="ignore").read()
for m in re.finditer(r"function\s+([A-Za-z0-9_]*[Rr]arity[A-Za-z0-9_]*)\s*\(", txt):
    ln = txt[:m.start()].count("\n") + 1
    print("  %-46s line %d" % (m.group(1), ln))

print()
print("=" * 84)
print("四、ApplicationRarityUpgrade / ApplyRarity 之类的实现（若有）")
print("=" * 84)
for name in ["ApplyRarity", "SetRarity", "GetRarityMultiplier", "RarityMultiplier",
             "CalcRarityValue", "ApplyTraitRarity"]:
    for m in re.finditer(r"function\s+" + name + r"\s*\(", txt):
        ln = txt[:m.start()].count("\n")
        print("  --- %s @ TraitScripts.lua:%d ---" % (name, ln + 1))
        ls = txt.split("\n")
        for k in range(ln, min(len(ls), ln + 25)):
            print("  %5d| %s" % (k + 1, ls[k].rstrip()[:140]))
        print()
