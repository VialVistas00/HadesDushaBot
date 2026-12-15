import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "TraitData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

# 1) AphroditeSecondaryTrait 自己的 RarityLevels（如果有）
m = re.search(r"^\tAphroditeSecondaryTrait\s*=\s*$", c, re.M)
if m:
    s = c[: m.start()].count("\n")
    depth = 0
    end = s
    for j in range(s, min(s + 260, len(lines))):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > s:
            end = j
            break
    seg = "\n".join(lines[s: end + 1])
    print("=== AphroditeSecondaryTrait 范围 L%d - L%d（共 %d 行）===" % (s + 1, end + 1, end - s + 1))
    print("  含 RarityLevels:", "RarityLevels" in seg)
    print("  含 InheritFrom:", re.findall(r'InheritFrom\s*=\s*\{([^}]*)\}', seg))
    # 找 RarityLevels 块
    rm = re.search(r"RarityLevels\s*=\s*\n\t*\{", seg)
    if rm:
        idx = seg.find("RarityLevels")
        print("\n  RarityLevels 位置（相对）:", idx)
        print(seg[idx: idx + 600])

# 2) ShopTier1Trait 定义
print("\n\n=== ShopTier1Trait 定义 ===")
m2 = re.search(r"^\tShopTier1Trait\s*=\s*$", c, re.M)
if m2:
    s2 = c[: m2.start()].count("\n")
    depth = 0
    end2 = s2
    for j in range(s2, min(s2 + 80, len(lines))):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > s2:
            end2 = j
            break
    print("  位置: L%d - L%d" % (s2 + 1, end2 + 1))
    for k in range(s2, end2 + 1):
        print("  %d: %s" % (k + 1, lines[k].rstrip()[:150]))
