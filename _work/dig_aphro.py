import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "TraitData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

print("=== 先看 L8100-8200 ===")
for i in range(8099, min(8201, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:150]))

print("\n\n=== AphroditeSecondaryTrait 定义在哪 ===")
m = re.search(r"^\tAphroditeSecondaryTrait\s*=\s*$", c, re.M)
if m:
    s = c[: m.start()].count("\n")
    depth = 0
    end = s
    for j in range(s, min(s + 120, len(lines))):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > s:
            end = j
            break
    print("  位置: L%d - L%d" % (s + 1, end + 1))
    print()
    for k in range(s, end + 1):
        print("  %d: %s" % (k + 1, lines[k].rstrip()[:150]))
else:
    print("  未找到")
