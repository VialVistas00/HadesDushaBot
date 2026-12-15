import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
fp = r"D:\hades-kb\raw\hades2\Scripts\WorldUpgradeData.lua"
t = open(fp, encoding="utf-8", errors="replace").read()
lines = t.split("\n")
for name in ("WorldUpgradeFountainUpgrade1", "WorldUpgradeGarden", "WorldUpgradeBossDifficultyT2"):
    m = re.search(r"^\t" + name + r"\s*=\s*$", t, re.M)
    if not m:
        print("!! 找不到", name); continue
    ln = t[:m.start()].count("\n") + 1
    print("=" * 70)
    print(f"{name}  @ line {ln}")
    for i in range(ln - 1, min(len(lines), ln + 55)):
        print(f"{i+1:5d}| {lines[i]}")
