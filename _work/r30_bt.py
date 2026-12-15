import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"D:\hades-kb\raw\hades2\Scripts"
fp = os.path.join(S, "BountyData.lua")
t = open(fp, encoding="utf-8", errors="replace").read()
lines = t.split("\n")
print("总行数", len(lines))
for name in ("PackageBountyStarter", "PackageBountyGold", "PackageBountyChaosIntro"):
    m = re.search(r"^\t" + name + r"\s*=\s*$", t, re.M)
    if not m:
        print("!! 找不到", name); continue
    ln = t[:m.start()].count("\n") + 1
    print("=" * 70); print(f"{name} @ {ln}")
    for i in range(ln - 1, min(len(lines), ln + 40)):
        print(f"{i+1:5d}| {lines[i][:150]}")
