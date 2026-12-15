import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

TXT1 = r"D:\hades-kb\raw\hades1\Game\Text\zh-CN"
print("=== 一代 zh-CN 文件列表 ===")
for fn in sorted(os.listdir(TXT1)):
    print("  %s  %.1fKB" % (fn, os.path.getsize(os.path.join(TXT1, fn)) / 1024))

TARGETS = [
    "ShieldBaseUpgradeTrait",
    "ShieldRushBonusProjectileTrait",
    "ShieldTwoShieldTrait",
    "ShieldLoadAmmoTrait",
]

print()
print("=== 搜索形态名所在文件 ===")
for t in TARGETS:
    print("\n-- %s --" % t)
    found = False
    for fn in sorted(os.listdir(TXT1)):
        if not fn.endswith(".sjson"):
            continue
        p = os.path.join(TXT1, fn)
        c = open(p, encoding="utf-8", errors="ignore").read()
        if t not in c:
            continue
        lines = c.split("\n")
        for i, l in enumerate(lines):
            if re.search(r'Id\s*=\s*"' + re.escape(t) + r'"', l):
                print("  [%s] L%d" % (fn, i + 1))
                for j in range(i, min(i + 4, len(lines))):
                    print("    %s" % lines[j].strip()[:150])
                found = True
                break
        if found:
            break
    if not found:
        print("  (所有文件都没有)")
