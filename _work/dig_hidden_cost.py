import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
wud = open(os.path.join(SD1, "WeaponUpgradeData.lua"), encoding="utf-8", errors="ignore").read()
wlines = wud.split("\n")

# 看隐藏形态的完整块，确认 Costs 在哪
for trait in ("SwordConsecrationTrait", "SpearSpinTravel", "ShieldLoadAmmoTrait",
              "BowBondTrait", "FistDetonateTrait", "GunLoadedGrenadeTrait"):
    for i, l in enumerate(wlines):
        if 'TraitName = "%s"' % trait in l:
            start = i
            while start > 0 and wlines[start].strip() != "{":
                start -= 1
            depth = 0
            end = start
            for j in range(start, min(start + 55, len(wlines))):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    end = j
                    break
            print("=" * 55)
            print(trait, "L%d-%d" % (start + 1, end + 1))
            for k in range(start, end + 1):
                print("  %d: %s" % (k + 1, wlines[k].rstrip()[:140]))
            print()
            break
