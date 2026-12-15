import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# GetProcessedValue 是真正把 RarityMultiplier 乘进去的地方
print("=== GetProcessedValue 定义 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    m = re.search(r"function GetProcessedValue\b", c)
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

# RarityMultiplier 被用在哪些算式里
print("\n\n=== RarityMultiplier 出现处 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "RarityMultiplier" not in c:
        continue
    lines = c.split("\n")
    print("\n--- %s (%d 处) ---" % (fn, c.count("RarityMultiplier")))
    for i, l in enumerate(lines):
        if "RarityMultiplier" in l:
            print("  L%d: %s" % (i + 1, l.strip()[:145]))
