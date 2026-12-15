# -*- coding: utf-8 -*-
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

print("=" * 78)
print("一、RoomManager.lua:1535 上下文（AspectsUnlocked 在哪被置真）")
print("=" * 78)
lines = open(os.path.join(SD1, "RoomManager.lua"), encoding="utf-8", errors="ignore").read().split("\n")
for i in range(max(0, 1505), min(len(lines), 1555)):
    print("%5d| %s" % (i + 1, lines[i].rstrip()[:155]))

print()
print("=" * 78)
print("二、GameStateFlagData.lua:13 AspectsUnlocked 定义")
print("=" * 78)
g = open(os.path.join(SD1, "GameStateFlagData.lua"), encoding="utf-8", errors="ignore").read().split("\n")
for i in range(max(0, 5), min(len(g), 30)):
    print("%5d| %s" % (i + 1, g[i].rstrip()[:150]))

print()
print("=" * 78)
print("三、ShopTier1Trait 的 RarityLevels（爱神特攻继承它）")
print("=" * 78)
td = open(os.path.join(SD1, "TraitData.lua"), encoding="utf-8", errors="ignore").read()
tl = td.split("\n")
m = re.search(r'^\s*ShopTier1Trait\s*=', td, re.M)
if m:
    ln = td[:m.start()].count("\n")
    print("定义 @ TraitData.lua:%d" % (ln + 1))
    for i in range(ln, min(len(tl), ln + 30)):
        print("%5d| %s" % (i + 1, tl[i].rstrip()[:150]))
else:
    print("未找到 ShopTier1Trait")
