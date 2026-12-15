import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
Z = r"D:\hades-kb\raw\hades2\Game\Text\zh-CN"
KEYS = ["Broker", "PickaxePointPlural", "EncounterPlural", "GodBoonPlural", "ToolPickaxe"]
for fn in sorted(os.listdir(Z)):
    if not fn.endswith(".sjson"): continue
    t = open(os.path.join(Z, fn), encoding="utf-8", errors="replace").read()
    for k in KEYS:
        for m in re.finditer(r'Id = "' + k + r'"\s*\n\s+DisplayName = "([^"]*)"', t):
            print(f"{fn}: {k} = {m.group(1)}")
