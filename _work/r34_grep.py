import io, sys, os, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"D:\hades-kb\raw\hades1\Scripts"
n = 0
for fn in sorted(os.listdir(S)):
    if not fn.endswith(".lua"): continue
    t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
    for i, line in enumerate(t.split("\n"), 1):
        if "GiftPoints" in line:
            print(f"  {fn}:{i}  {line.strip()[:150]}")
            n += 1
            if n >= 25: break
    if n >= 25: break
print()
print("=== turn 状态 ===", time.strftime("%H:%M:%S"))
lines = [l for l in open(r"C:\qq-bridge\state\bridge.log", encoding="utf-8", errors="ignore").read().split("\n") if l.strip()]
for l in lines[-3:]: print("  ", l[:170])
