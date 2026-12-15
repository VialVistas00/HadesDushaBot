import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"D:\hades-kb\raw\hades2\Scripts"
for key in ("RewardStoreOverrides", "RandomMetaUpgradeCostTotal"):
    print("#" * 70); print("###", key)
    n = 0
    for fn in sorted(os.listdir(S)):
        if not fn.endswith(".lua"): continue
        t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
        for m in re.finditer(re.escape(key), t):
            ln = t[:m.start()].count("\n") + 1
            print(f"  {fn}:{ln}  {t.split(chr(10))[ln-1].strip()[:140]}")
            n += 1
            if n > 12: break
        if n > 12: break
