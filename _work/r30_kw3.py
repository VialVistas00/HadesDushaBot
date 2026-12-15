import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
Z = r"D:\hades-kb\raw\hades2\Game\Text\zh-CN"
want = ["Broker", "PickaxePointPlural", "PickaxePoint", "EncounterPlural", "GodBoonPlural", "AlchemyRecipe"]
for fn in sorted(os.listdir(Z)):
    if not fn.endswith(".sjson"): continue
    t = open(os.path.join(Z, fn), encoding="utf-8", errors="replace").read()
    for w in want:
        for m in list(re.finditer(r'Id = "' + w + r'"[^}]{0,120}', t))[:2]:
            print(f"[{fn}] {m.group(0)[:160]}")
            print()
