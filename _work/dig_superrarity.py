import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 1) Interactables.lua:658 附近
p = os.path.join(SD1, "Interactables.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
print("=== Interactables.lua L640-700 ===")
for i in range(639, min(701, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:150]))

# 2) AddSuperRarityBoost 定义在哪
print("\n=== AddSuperRarityBoost / SuperRarityBoost 全库搜索 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    fp = os.path.join(SD1, fn)
    c = open(fp, encoding="utf-8", errors="ignore").read()
    if "SuperRarity" in c:
        cl = c.split("\n")
        print("\n--- %s (%d 处) ---" % (fn, c.count("SuperRarity")))
        for i, l in enumerate(cl):
            if "SuperRarity" in l:
                print("  L%d: %s" % (i + 1, l.strip()[:145]))
