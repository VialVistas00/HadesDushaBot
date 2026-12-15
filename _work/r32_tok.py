import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

print("=== bridge.js 里 token / auth 相关 ===")
p = r"C:\qq-bridge\src\bridge.js"
lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
n = 0
for i, l in enumerate(lines, 1):
    if re.search(r"authToken|dsh.*token|token.*dsh|sessionToken|credentials", l, re.I):
        print(f"  {i}: {l.strip()[:150]}")
        n += 1
        if n > 25: break

print()
print("=== DSH 目录里的 token/凭据文件 ===")
for base in (r"C:\Users\HPCT\.dsh", r"C:\Users\HPCT\AppData\Roaming\@deepseek-ai\dsh-desktop"):
    if not os.path.isdir(base): continue
    for f in sorted(os.listdir(base)):
        fp = os.path.join(base, f)
        if os.path.isfile(fp) and re.search(r"token|auth|cred|session|state", f, re.I):
            print(f"  {fp}  {os.path.getsize(fp)}")
