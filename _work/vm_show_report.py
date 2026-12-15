import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
p = r"D:\hades-kb\_work\gaps_report.md"
t = open(p, encoding="utf-8", errors="replace").read()
print(t[:3000])
