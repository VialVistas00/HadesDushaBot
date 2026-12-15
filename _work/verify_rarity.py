# -*- coding: utf-8 -*-
"""核证：破甲暴击的 CriticalHealthBufferMultiplier 到底吃不吃稀有度倍率。
1) GetTotalHeroTraitValue 是否应用 RarityLevels
2) DuplicateMultiplier 的值
3) CriticalBufferMultiplierTrait 自己的 RarityLevels（如果有）
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

print("=" * 84)
print("一、CriticalBufferMultiplierTrait 原始块（含结束括号，看有无自己的 RarityLevels）")
print("=" * 84)
t = open(os.path.join(SD1, "TraitData.lua"), encoding="utf-8", errors="ignore").read()
lines = t.split("\n")
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tCriticalBufferMultiplierTrait\s*=\s*$", l):
        start = i
        break
if start is not None:
    depth = 0
    started = False
    for i in range(start, min(len(lines), start + 40)):
        s = lines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > start:
            print("   （块结束于 line %d，全文 %d 行）" % (i + 1, i + 1 - start))
            break

print()
print("=" * 84)
print("二、DuplicateMultiplier 定义")
print("=" * 84)
for f in sorted(os.listdir(SD1)):
    if not f.endswith(".lua"):
        continue
    p = os.path.join(SD1, f)
    txt = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"^\s*DuplicateMultiplier\s*=\s*([^\n]*)", txt, re.M):
        ln = txt[:m.start()].count("\n") + 1
        print("  %-30s:%-6d DuplicateMultiplier = %s" % (f, ln, m.group(1).strip()[:120]))

print()
print("=" * 84)
print("三、GetTotalHeroTraitValue 定义（看它叠不叠 RarityLevels）")
print("=" * 84)
for f in sorted(os.listdir(SD1)):
    if not f.endswith(".lua"):
        continue
    p = os.path.join(SD1, f)
    txt = open(p, encoding="utf-8", errors="ignore").read()
    m = re.search(r"function\s+GetTotalHeroTraitValue\s*\(([^)]*)\)", txt)
    if not m:
        continue
    ln = txt[:m.start()].count("\n")
    print("  %s:%d" % (f, ln + 1))
    ls = txt.split("\n")
    for k in range(ln, min(len(ls), ln + 30)):
        print("  %5d| %s" % (k + 1, ls[k].rstrip()[:140]))
    break

print()
print("=" * 84)
print("四、RarityLevels 的 Multiplier 在哪被消费（搜 Multiplier 与 Rarity 的关系）")
print("=" * 84)
PAT = r"(RarityLevels?[^\n]{0,60}|GetRarityValue|rarityMultiplier|MinMultiplier)"
hits = 0
for f in ["Combat.lua", "TraitLogic.lua", "TraitData.lua"]:
    p = os.path.join(SD1, f)
    if not os.path.isfile(p):
        continue
    txt = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"(function\s+\w*[Rr]arity\w*|[Mm]inMultiplier|[Mm]axMultiplier)", txt):
        ln = txt[:m.start()].count("\n") + 1
        line = txt.split("\n")[ln - 1].strip()
        if "function" in line:
            print("  %-22s:%-6d %s" % (f, ln, line[:120]))
            hits += 1
        if hits > 18:
            break
    if hits > 18:
        break
