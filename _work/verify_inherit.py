# -*- coding: utf-8 -*-
"""InheritFrom 是否把父表的 RarityLevels 复制进子表？
如果继承含 RarityLevels → 破甲暴击会吃档位；
如果继承排除 RarityLevels（或商店道具走别的路径）→ 固定 ×2，与用户实测一致。
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

print("=" * 86)
print("一、搜 InheritFrom 的处理函数")
print("=" * 86)
targets = ["InheritableData", "SetupInheritance", "ProcessInheritance",
           "InheritFrom", "inheritFrom"]
for f in sorted(os.listdir(SD1)):
    if not f.endswith(".lua"):
        continue
    p = os.path.join(SD1, f)
    txt = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"function\s+([A-Za-z0-9_]*[Ii]nherit[A-Za-z0-9_]*)\s*\(", txt):
        ln = txt[:m.start()].count("\n") + 1
        print("  %-26s %-40s line %d" % (f, m.group(1), ln))

print()
print("=" * 86)
print("二、找具体实现并打印（含 RarityLevels 复制与否）")
print("=" * 86)
for f in sorted(os.listdir(SD1)):
    if not f.endswith(".lua"):
        continue
    p = os.path.join(SD1, f)
    txt = open(p, encoding="utf-8", errors="ignore").read()
    m = re.search(r"function\s+(SetupInheritanceInto[A-Za-z0-9_]*|InheritFrom[A-Za-z0-9_]*|"
                  r"[A-Za-z0-9_]*Inherit[A-Za-z0-9_]*)\s*\(", txt)
    if not m:
        continue
    ln = txt[:m.start()].count("\n")
    ls = txt.split("\n")
    print("--- %s:%d  %s ---" % (f, ln + 1, m.group(1)))
    for k in range(ln, min(len(ls), ln + 40)):
        print("%5d| %s" % (k + 1, ls[k].rstrip()[:140]))
    print()
    break

print("=" * 86)
print("三、TraitData.lua 里有没有对 CriticalBufferMultiplierTrait 的覆盖/补充定义")
print("=" * 86)
t = open(os.path.join(SD1, "TraitData.lua"), encoding="utf-8", errors="ignore").read()
occur = [m.start() for m in re.finditer(r"CriticalBufferMultiplierTrait", t)]
print("  出现 %d 次：" % len(occur))
for pos in occur:
    ln = t[:pos].count("\n") + 1
    print("    line %-6d %s" % (ln, t.split("\n")[ln - 1].strip()[:120]))

print()
print("=" * 86)
print("四、ShopTier2Trait 有几个同名定义？")
print("=" * 86)
for m in re.finditer(r"^\s*ShopTier2Trait\s*=", t, re.M):
    ln = t[:m.start()].count("\n") + 1
    print("    line %d" % ln)

print()
print("=" * 86)
print("五、对比：ArtemisCriticalTrait（干净利落）自己写了 RarityLevels")
print("=" * 86)
for i, l in enumerate(t.split("\n")):
    if re.match(r"^\tArtemisCriticalTrait\s*=\s*$", l):
        for k in range(i, min(i + 10, len(t.split("\n")))):
            print("%5d| %s" % (k + 1, t.split("\n")[k].rstrip()[:120]))
        break
