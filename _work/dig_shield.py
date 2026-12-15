import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

p = os.path.join(SD1, "WeaponUpgradeData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

# 找 ShieldWeapon 段
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tShieldWeapon\s*=\s*$", l):
        start = i
        break

print("=== ShieldWeapon 段（L%d 起）===" % (start + 1 if start else -1))
if start is not None:
    depth = 0
    for i in range(start, min(start + 140, len(lines))):
        print("  %d: %s" % (i + 1, lines[i].rstrip()[:150]))
        depth += lines[i].count("{") - lines[i].count("}")
        if i > start + 2 and depth <= 0:
            break
