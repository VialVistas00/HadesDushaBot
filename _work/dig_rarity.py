import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 1) RarityBonus 到底怎么用的：搜所有引用
print("=== RarityBonus 的使用点 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "RarityBonus" not in c:
        continue
    lines = c.split("\n")
    print("\n--- %s (%d 处) ---" % (fn, c.count("RarityBonus")))
    for i, l in enumerate(lines):
        if "RarityBonus" in l:
            print("  L%d: %s" % (i + 1, l.strip()[:150]))

# 2) 稀有度档位定义
print("\n\n=== Rarity 相关定义 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if re.search(r"^\s*Rarity\s*=", c, re.M) or "RarityOrder" in c or "TraitRarity" in c:
        print("  候选文件: %s" % fn)
