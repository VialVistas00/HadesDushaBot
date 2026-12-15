import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 1) RoomManager 里 RarityBonus 的完整上下文
p = os.path.join(SD1, "RoomManager.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")
print("=== RoomManager.lua L2740-2790 ===")
for i in range(2739, min(2791, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:140]))

# 2) 找稀有度档位顺序
print("\n=== 稀有度档位（TraitRarity / Rarity 枚举）===")
for fn in ("TraitScripts.lua", "UpgradeChoice.lua", "EventPresentation.lua"):
    p2 = os.path.join(SD1, fn)
    if not os.path.isfile(p2):
        continue
    c2 = open(p2, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"(Rarity\w*)\s*=\s*\{([^}]{0,300})\}", c2):
        print("  [%s] %s = {%s}" % (fn, m.group(1), re.sub(r"\s+", " ", m.group(2))[:200]))

print("\n=== Common/Rare/Epic/Heroic 定义 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p3 = os.path.join(SD1, fn)
    c3 = open(p3, encoding="utf-8", errors="ignore").read()
    if "RarityLevels" in c3:
        print("  含 RarityLevels: %s" % fn)
        idx = c3.find("RarityLevels")
        print("   " + c3[max(0, idx - 100): idx + 500].replace("\n", "\n   ")[:700])
        break
