import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 找 RareChance / EpicChance / HeroicChance / LegendaryChance 的基础定义
print("=== 稀有度基础概率定义（BoonData 里的 Chance）===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "RareChance" not in c:
        continue
    lines = c.split("\n")
    print("\n--- %s ---" % fn)
    cnt = 0
    for i, l in enumerate(lines):
        if re.search(r"(RareChance|EpicChance|HeroicChance|LegendaryChance)\s*=", l):
            print("  L%d: %s" % (i + 1, l.strip()[:140]))
            cnt += 1
            if cnt > 12:
                break

# 看 BoonData 开头的全局稀有度配置
print("\n\n=== BoonData 里稀有度概率段 ===")
p = os.path.join(SD1, "BoonData.lua")
if os.path.isfile(p):
    c = open(p, encoding="utf-8", errors="ignore").read()
    lines = c.split("\n")
    for i, l in enumerate(lines):
        if "RareChance" in l or "DefaultRarity" in l:
            s = max(0, i - 3)
            print("  L%d 附近:" % (i + 1))
            for j in range(s, min(i + 10, len(lines))):
                print("    %d: %s" % (j + 1, lines[j].rstrip()[:130]))
            print()
            break
