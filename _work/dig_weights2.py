import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

p = os.path.join(SD1, "HeroData.lua")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")
print("=== HeroData.lua L130-180（稀有度基础值）===")
for i in range(129, min(181, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:140]))

print("\n=== RoomData.lua L310-335（房间覆盖段）===")
p2 = os.path.join(SD1, "RoomData.lua")
c2 = open(p2, encoding="utf-8", errors="ignore").read()
l2 = c2.split("\n")
for i in range(309, min(336, len(l2))):
    print("  %d: %s" % (i + 1, l2[i].rstrip()[:140]))
