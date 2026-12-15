import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
zh = r"D:\hades-kb\raw\hades2\Game\Text\zh-CN\HelpText.zh-CN.sjson"
t = open(zh, encoding="utf-8", errors="replace").read()
for k in ("PlantIShaderot", "OreOIron", "MixerHBoss", "MetaFabric", "CardUpgradePoints"):
    for suf in ("", "_Details", "_Flavor"):
        pat = r'Id = "' + re.escape(k + suf) + r'"'
        m = re.search(pat, t)
        if not m:
            continue
        seg = t[m.start(): m.start() + 460]
        print("=" * 60)
        print(seg.split("}")[0])
print()
print("### BountyData 线索")
S = r"D:\hades-kb\raw\hades2\Scripts"
for fn in sorted(os.listdir(S)):
    if "bounty" in fn.lower():
        p = os.path.join(S, fn)
        print(" ", fn, os.path.getsize(p))
