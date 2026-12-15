import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# SuperTemporaryBoonRarityTrait 全库用途
print("=== SuperTemporaryBoonRarityTrait 全库搜索 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    fp = os.path.join(SD1, fn)
    c = open(fp, encoding="utf-8", errors="ignore").read()
    if "SuperTemporaryBoonRarityTrait" in c:
        cl = c.split("\n")
        print("\n--- %s (%d 处) ---" % (fn, c.count("SuperTemporaryBoonRarityTrait")))
        for i, l in enumerate(cl):
            if "SuperTemporaryBoonRarityTrait" in l:
                print("  L%d: %s" % (i + 1, l.strip()[:150]))

# GetUpgradedRarity 完整实现
print("\n\n=== GetUpgradedRarity 完整实现 ===")
p = os.path.join(SD1, "UpgradeChoice.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
for i, l in enumerate(lines):
    if "function GetUpgradedRarity" in l:
        depth = 0
        for j in range(i, min(i + 60, len(lines))):
            print("  %d: %s" % (j + 1, lines[j].rstrip()[:150]))
            depth += lines[j].count("{") - lines[j].count("}")
            if j > i + 2 and lines[j].strip() == "end" and depth <= 0:
                break
        break
