import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 找一个简单祝福，把它的 BaseValue 和三档倍率都抽出来
p = os.path.join(SD1, "TraitData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

# ZeusRushTrait 是 x1/1.5/2/2.5 组的代表
for target in ("ZeusRushTrait", "PerfectDashBoltTrait", "FistBaseUpgradeTrait"):
    m = re.search(r"^\t" + target + r"\s*=\s*$", c, re.M)
    if not m:
        print("%s 未找到" % target)
        continue
    s = c[: m.start()].count("\n")
    depth = 0
    end = s
    for j in range(s, min(s + 90, len(lines))):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > s:
            end = j
            break
    print("=" * 58)
    print("%s  L%d-%d" % (target, s + 1, end + 1))
    for k in range(s, end + 1):
        print("  %d: %s" % (k + 1, lines[k].rstrip()[:145]))
    print()
