import io, sys, json, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
st = urllib.request.urlopen("http://127.0.0.1:8137/health", timeout=8).status
print("health:", st)
lib = json.load(open(r"D:\hades-kb\index\recipe_lib.json", encoding="utf-8"))
print("recipe_lib:", {g: len(lib[g]) for g in lib})
for rid in ("WorldUpgradeFountainUpgrade1", "DaggerHomingThrowAspect", "CardUpgradePoints", "PackageBountyOceanus", "OreOIron"):
    for g in lib:
        if rid in lib[g]:
            r = lib[g][rid]
            print(f"  {rid:<32} kind={r.get('kind'):<10} desc={len(r.get('description') or '')}字 src={len(r.get('sources') or [])}")
