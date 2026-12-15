import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

# 1) 我的 LootData.lua 里纱线在哪些行
p = os.path.join(SD1, "LootData.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
print("=== LootData.lua 里 Yarn / Ariadne / 8172 相关 ===")
for i, l in enumerate(lines):
    if re.search(r"(Yarn|Ariadne|BuffFutureRarity|TempRarity)", l):
        print("  L%d: %s" % (i + 1, l.strip()[:150]))

print()
print("=== 我这份 LootData.lua 总行数 ===")
print("  ", len(lines))

# 2) 确认 CoopNet 相关是否真在附近
print()
print("=== CoopNet 出现在哪些行 ===")
cnt = 0
for i, l in enumerate(lines):
    if "Coop" in l or "CoopNet" in l:
        print("  L%d: %s" % (i + 1, l.strip()[:130]))
        cnt += 1
        if cnt > 10:
            break
if cnt == 0:
    print("  (全文没有 CoopNet)")
