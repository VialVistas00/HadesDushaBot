import os
import re
import base64

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
p = os.path.join(SD2, "RequirementsData.lua")
src = open(p, encoding="utf-8", errors="ignore").read()
alll = src.split("\n")

TARGETS = ["OlympianOnSpawnVoiceLinesAllowed", "NoRecentFieldNPCEncounter",
           "StackUpgradeLegal", "OdysseusWandering", "NoRecentBecomingCloserEvent",
           "NoRecentInspectPointUsed", "NoRecentNemesisEncounter", "NoRecentChaosEncounter"]

lines = []
for t in TARGETS:
    m = re.search(r'^\t' + re.escape(t) + r'\s*=\s*$', src, re.M)
    if not m:
        lines.append(f"=== {t}: 无定义 ===")
        lines.append("")
        continue
    s = src[:m.start()].count("\n")
    lines.append(f"=== {t}  (L{s+1}) ===")
    depth = 0
    for i in range(s, min(s + 35, len(alll))):
        lines.append(f"  {i+1}: {alll[i].rstrip()}")
        depth += alll[i].count("{") - alll[i].count("}")
        if i > s + 2 and depth <= 0:
            break
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
