import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
H1 = r"D:\hades-kb\raw\hades1"
S = os.path.join(H1, "Scripts")

print("### CerberusKey in Scripts")
for fn in sorted(os.listdir(S)):
    if not fn.endswith(".lua"): continue
    t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"CerberusKey", t):
        ln = t[:m.start()].count("\n") + 1
        print(f"  {fn}:{ln}  {t.split(chr(10))[ln-1].strip()[:150]}")

print()
print("### ForceChanceByRemainingWings")
for fn in sorted(os.listdir(S)):
    if not fn.endswith(".lua"): continue
    t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"ForceChanceByRemainingWings", t):
        ln = t[:m.start()].count("\n") + 1
        print(f"  {fn}:{ln}  {t.split(chr(10))[ln-1].strip()[:150]}")

print()
print("### zh-CN CerberusKey")
Z = os.path.join(H1, "Game", "Text", "zh-CN")
for fn in sorted(os.listdir(Z)):
    if not fn.endswith(".sjson"): continue
    t = open(os.path.join(Z, fn), encoding="utf-8", errors="replace").read()
    for m in list(re.finditer("CerberusKey", t))[:2]:
        s = m.start(); ln = t[:s].count("\n") + 1
        bs = t.rfind("\n    {", 0, s)
        print(f"--- {fn}:{ln}")
        print(t[bs:bs+300] if bs > 0 else t[s:s+300])
