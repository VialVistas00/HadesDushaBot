import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "WeaponUpgradeScripts.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

print("=== CanUpgradeWeapon 定义 ===")
for i, l in enumerate(lines):
    if "function CanUpgradeWeapon" in l:
        depth = 0
        for j in range(i, min(i + 40, len(lines))):
            print("  %d: %s" % (j + 1, lines[j].rstrip()[:145]))
            depth += lines[j].count("{") - lines[j].count("}")
            if j > i + 2 and depth <= 0 and lines[j].strip() == "end":
                break
        break

print("\n=== 形态是否解锁的判定 ===")
for i, l in enumerate(lines):
    if re.search(r"(AspectUnlocked|IsAspectUnlocked|WeaponUpgradeUnlocked|GetWeaponUpgrades)", l):
        print("  L%d: %s" % (i + 1, l.strip()[:140]))
