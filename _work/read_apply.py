import io
import sys
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "Interactables.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")

print("=== Interactables.lua L1150-1260（rarityMultiplier 应用处）===")
for i in range(1149, min(1261, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:152]))
