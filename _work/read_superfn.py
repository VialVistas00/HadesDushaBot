import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"
p = os.path.join(SD1, "TraitScripts.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")

print("=== TraitScripts.lua L2360-2450（AddSuperRarityBoost 及周边）===")
for i in range(2359, min(2451, len(lines))):
    print("  %d: %s" % (i + 1, lines[i].rstrip()[:155]))
