import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# ProcessTraitData 实现
print("=== ProcessTraitData 定义 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    m = re.search(r"function ProcessTraitData\b", c)
    if m:
        s = c[: m.start()].count("\n")
        lines = c.split("\n")
        print("\n--- %s L%d ---" % (fn, s + 1))
        depth = 0
        for j in range(s, min(s + 90, len(lines))):
            print("  %d: %s" % (j + 1, lines[j].rstrip()[:150]))
            depth += lines[j].count("{") - lines[j].count("}")
            if j > s + 3 and lines[j].strip() == "end" and depth <= 0:
                break
        break

# 稀有度 -> 倍率的实际应用点
print("\n\n=== 哪里读 RarityLevels 里的 MinMultiplier ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "MinMultiplier" not in c:
        continue
    lines = c.split("\n")
    print("\n--- %s (%d 处) ---" % (fn, c.count("MinMultiplier")))
    for i, l in enumerate(lines):
        if "MinMultiplier" in l or "MaxMultiplier" in l:
            print("  L%d: %s" % (i + 1, l.strip()[:145]))
