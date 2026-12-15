import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 1) 基础 roll 权重（RarityBonus 加之前的值）
p = os.path.join(SD1, "RoomManager.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")
print("=== RoomManager.lua L2690-2748 基础权重 ===")
for i in range(2689, min(2748, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:150]))

# 2) GetRarityValue 定义
print("\n=== GetRarityValue 定义 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    fp = os.path.join(SD1, fn)
    cc = open(fp, encoding="utf-8", errors="ignore").read()
    m = re.search(r"function GetRarityValue[^\n]*\n", cc)
    if m:
        s = cc[:m.start()].count("\n")
        cl = cc.split("\n")
        print("  [%s] L%d" % (fn, s + 1))
        for j in range(s, min(s + 18, len(cl))):
            print("    %d: %s" % (j + 1, cl[j].rstrip()[:140]))

# 3) Rarity 表定义（普通/稀有/史诗/英雄/传说）
print("\n=== TraitScripts 里的 Rarity 表 ===")
p2 = os.path.join(SD1, "TraitScripts.lua")
c2 = open(p2, encoding="utf-8", errors="ignore").read()
cl2 = c2.split("\n")
for i, l in enumerate(cl2):
    if re.match(r"^\s*Rarity\s*=\s*$", l) or "RarityLevels" in l:
        print("  L%d: %s" % (i + 1, l.strip()[:100]))
        for j in range(i, min(i + 14, len(cl2))):
            print("    %d: %s" % (j + 1, cl2[j].rstrip()[:130]))
        print()
