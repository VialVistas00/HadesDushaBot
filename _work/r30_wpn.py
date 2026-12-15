import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
Z = r"D:\hades-kb\raw\hades2\Game\Text\zh-CN"
KEYS = ["WeaponStaffSwing", "WeaponDagger", "WeaponAxe", "WeaponTorch", "WeaponLob", "WeaponSuit",
        "TrialUpgrade", "ApolloUpgrade", "PoseidonUpgrade", "ZeusUpgrade", "BossPreDamageKeepsake"]
for fn in sorted(os.listdir(Z)):
    if not fn.endswith(".sjson"): continue
    t = open(os.path.join(Z, fn), encoding="utf-8", errors="replace").read()
    for k in KEYS:
        for m in list(re.finditer(r'Id = "' + k + r'"[^}]{0,140}?DisplayName = "([^"]*)"', t))[:1]:
            print(f"{fn:32s} {k:24s} = {m.group(1)}")
