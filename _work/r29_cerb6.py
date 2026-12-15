import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
H1 = r"D:\hades-kb\raw\hades1"
S = os.path.join(H1, "Scripts")

def show(fn, a, b):
    lines = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read().split("\n")
    print("=" * 70); print(f"{fn} [{a}-{b}]")
    for i in range(a - 1, min(len(lines), b)):
        print(f"{i+1:5d}| {lines[i]}")

show("ConsumableData.lua", 636, 690)
print()
show("RunManager.lua", 620, 665)
print()
print("### zh-CN: 搜 CerberusKey / 萨提尔")
Z = os.path.join(H1, "Game", "Text", "zh-CN")
for fn in sorted(os.listdir(Z)):
    if not fn.endswith(".sjson"): continue
    t = open(os.path.join(Z, fn), encoding="utf-8", errors="replace").read()
    for key in ("CerberusKey", "萨提尔袋"):
        for m in list(re.finditer(key, t))[:2]:
            s = m.start(); ln = t[:s].count("\n") + 1
            bs = t.rfind("\n    {", 0, s)
            print(f"--- {fn}:{ln} [{key}]")
            print(t[bs:bs+320] if bs > 0 else t[s:s+320])
