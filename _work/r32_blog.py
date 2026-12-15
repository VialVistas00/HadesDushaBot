import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\qq-bridge\state\bridge.log"
lines = [l for l in open(p, encoding="utf-8", errors="ignore").read().split("\n") if l.strip()]
print("总行数", len(lines))
for l in lines[-25:]:
    print("  ", l[:180])
