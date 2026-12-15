import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
lines = open(P, encoding="utf-8").read().split("\n")
for i, l in enumerate(lines):
    if "agent-default-model" in l:
        print("=== profile 命中行", i + 1, "===")
        for j in range(max(0, i - 2), min(len(lines), i + 10)):
            print(f"{j+1:5d}| {lines[j]}")
        print()
for p in (r"C:\Users\HPCT\.dsh\settings.yaml", r"C:\Users\HPCT\.dsh\settings.yml"):
    if os.path.isfile(p):
        print("=== ", p, "===")
        print(open(p, encoding="utf-8").read()[:800])
