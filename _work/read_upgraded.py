import io
import sys
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "UpgradeChoice.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")

print("=== UpgradeChoice.lua L605-680（GetUpgradedRarity 完整）===")
for i in range(604, min(681, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:150]))

# TraitData 里 SuperTemporaryBoonRarityTrait 定义
print("\n\n=== TraitData.lua L20083-20115（两种纱线对比）===")
p2 = os.path.join(SD1, "TraitData.lua")
l2 = open(p2, encoding="utf-8", errors="ignore").read().split("\n")
for i in range(20082, min(20116, len(l2))):
    print("  %d: %s" % (i + 1, l2[i].rstrip()[:150]))
