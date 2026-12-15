import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

TXT1 = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"
p = os.path.join(TXT1, "TraitText.zh-CN.sjson")
c = open(p, encoding="utf-8", errors="ignore").read()
lines = c.split("\n")

TARGETS = [
    "ShieldBaseUpgradeTrait",
    "ShieldRushBonusProjectileTrait",
    "ShieldTwoShieldTrait",
    "ShieldLoadAmmoTrait",
]

for t in TARGETS:
    print("=" * 50)
    print(t)
    for i, l in enumerate(lines):
        if re.search(r'Id\s*=\s*"' + re.escape(t) + r'"\s*$', l):
            for j in range(i, min(i + 5, len(lines))):
                print("  %s" % lines[j].strip()[:140])
            break
    else:
        print("  (TraitText 未找到，试 HelpText)")
        p2 = os.path.join(TXT1, "HelpText.zh-CN.sjson")
        c2 = open(p2, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r'Id\s*=\s*"' + re.escape(t) + r'"', c2):
            seg = c2[m.start(): m.start() + 400]
            for line in seg.split("\n")[:5]:
                print("  %s" % line.strip()[:140])
            break
