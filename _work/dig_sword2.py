import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

TXT1 = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"

# SwordAmmoWaveTrait 在所有文件里搜
for fn in sorted(os.listdir(TXT1)):
    if not fn.endswith(".sjson"):
        continue
    p = os.path.join(TXT1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "SwordAmmoWaveTrait" in c:
        print("[%s]" % fn)
        lines = c.split("\n")
        for i, l in enumerate(lines):
            if "SwordAmmoWaveTrait" in l:
                for j in range(max(0, i - 1), min(i + 4, len(lines))):
                    print("  %d: %s" % (j + 1, lines[j].strip()[:160]))
                print()

# 同时确认剑2的真实名称机制：看 WeaponUpgradeData 里的字段
SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "WeaponUpgradeData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")
for i, l in enumerate(lines):
    if "SwordAmmoWaveTrait" in l:
        print("=== WeaponUpgradeData.lua L%d 附近 ===" % (i + 1))
        for j in range(max(0, i - 14), min(i + 10, len(lines))):
            print("  %d: %s" % (j + 1, lines[j].rstrip()[:140]))
        break
