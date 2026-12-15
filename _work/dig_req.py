import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
wud = open(os.path.join(SD1, "WeaponUpgradeData.lua"), encoding="utf-8", errors="ignore").read()
wlines = wud.split("\n")


def show_block(trait, label):
    for i, l in enumerate(wlines):
        if 'TraitName = "%s"' % trait in l:
            start = i
            while start > 0 and wlines[start].strip() != "{":
                start -= 1
            depth = 0
            end = start
            for j in range(start, min(start + 50, len(wlines))):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    end = j
                    break
            print("\n=== %s (%s) L%d-%d ===" % (label, trait, start + 1, end + 1))
            for k in range(start, end + 1):
                print("  %d: %s" % (k + 1, wlines[k].rstrip()[:140]))
            return


# 看一个普通形态（剑2）和一个隐藏形态（剑4）的完整块
show_block("SwordCriticalParryTrait", "剑2 普通形态")
show_block("DislodgeAmmoTrait", "剑3 普通形态")
show_block("SwordConsecrationTrait", "剑4 隐藏形态")
