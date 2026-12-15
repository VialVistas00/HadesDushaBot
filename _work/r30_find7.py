import os, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
DATA = r"D:\hades-kb\data"
T = {"PlantIShaderot","OreOIron","MixerHBoss","OreQScales","PlantIPoppy","OrePAdamant","OreChaosProtoplasm",
     "RewardStoreOverrides","RandomMetaUpgradeCostTotal"}
for fn in sorted(os.listdir(DATA)):
    if not fn.endswith(".json"): continue
    try:
        doc = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    except Exception:
        continue
    for e in doc.get("entries", []):
        if isinstance(e, dict) and e.get("id") in T:
            print(f"{fn:28s} {e['id']:24s} kind={e.get('kind')} title={e.get('title')}")
