import os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
for f in ("start-dshweb.bat", "start.bat", "restart.bat"):
    p = os.path.join(r"C:\qq-bridge", f)
    if os.path.isfile(p):
        print("=" * 60); print(p)
        print(open(p, encoding="utf-8", errors="ignore").read()[:1200])
print()
import glob
for p in glob.glob(r"C:\qq-bridge\*.bat") + glob.glob(r"C:\qq-bridge\scripts\*dsh*")[:6]:
    print("  ", p)
