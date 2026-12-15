import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# SuperRarityBoost 是不是某种 Trait 属性，被 GetProcessedTraitData 读取
print("=== GetProcessedTraitData 里有没有读 Rarity / Upgraded 的逻辑 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    m = re.search(r"function GetProcessedTraitData\b", c)
    if m:
        s = c[: m.start()].count("\n")
        lines = c.split("\n")
        print("\n--- %s L%d ---" % (fn, s + 1))
        depth = 0
        for j in range(s, min(s + 70, len(lines))):
            print("  %d: %s" % (j + 1, lines[j].rstrip()[:150]))
            depth += lines[j].count("{") - lines[j].count("}")
            if j > s + 3 and lines[j].strip() == "end" and depth <= 0:
                break
        break

# SuperRarityBoost 这个 key 名是否被别处读取
print("\n\n=== SuperRarityBoost 作为字段名 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"\bSuperRarityBoost\b", c):
        ln = c[: m.start()].count("\n") + 1
        lines = c.split("\n")
        print("  %s L%d: %s" % (fn, ln, lines[ln - 1].strip()[:140]))
