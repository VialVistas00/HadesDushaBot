import io
import sys
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "LootData.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")

print("=== LootData.lua L8130-8220 ===")
for i in range(8129, min(8221, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:150]))
