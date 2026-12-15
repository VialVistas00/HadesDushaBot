import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
lines = open(r"C:\qq-bridge\logs\bridge.out", encoding="utf-8", errors="replace").read().splitlines()
for l in lines[-18:]:
    print(l[:190])
