import io, sys, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
lines = [l for l in open(r"C:\qq-bridge\state\bridge.log", encoding="utf-8", errors="ignore").read().split("\n") if l.strip()]
print("现在:", time.strftime("%H:%M:%S"))
for l in lines[-6:]:
    print("  ", l[:170])
