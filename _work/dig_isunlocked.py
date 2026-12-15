import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "WeaponUpgradeScripts.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")

print("=== IsWeaponUpgradeUnlocked (L441 起) ===")
for j in range(440, min(500, len(lines))):
    print("  %d: %s" % (j + 1, lines[j].rstrip()[:145]))

print("\n=== GetNextWeaponUpgradeKeyCost ===")
for i, l in enumerate(lines):
    if "function GetNextWeaponUpgradeKeyCost" in l:
        for j in range(i, min(i + 25, len(lines))):
            print("  %d: %s" % (j + 1, lines[j].rstrip()[:145]))
        break
