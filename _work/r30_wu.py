import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"D:\hades-kb\raw\hades2\Scripts"
cands = [f for f in os.listdir(S) if "worldupgrade" in f.lower() or "worldup" in f.lower()]
print("候选文件:", cands)
for f in cands:
    p = os.path.join(S, f)
    print(f, os.path.getsize(p))
    t = open(p, encoding="utf-8", errors="replace").read()
    print("  行数", t.count("\n"))
    print("  前 40 行:")
    for i, l in enumerate(t.split("\n")[:40], 1):
        print(f"   {i:4d}| {l[:150]}")
