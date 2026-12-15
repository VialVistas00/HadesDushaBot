import io, sys, os, re, subprocess, glob, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

D = r"C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"
print("=== dsh --help ===")
try:
    r = subprocess.run([D, "--help"], capture_output=True, timeout=60)
    out = (r.stdout or b"").decode("utf-8", "replace") + (r.stderr or b"").decode("utf-8", "replace")
    print(out[:1500])
except Exception as e:
    print("<err>", e)

print()
print("=== DSH 数据目录里最近的会话/状态文件 ===")
roots = [r"C:\Users\HPCT\.dsh", r"C:\qq-bridge\state"]
for root in roots:
    if not os.path.isdir(root): continue
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            try:
                mt = os.path.getmtime(fp)
                sz = os.path.getsize(fp)
            except Exception:
                continue
            if sz < 5_000_000:
                files.append((mt, fp))
    files.sort(reverse=True)
    print(f"--- {root}: 最近 8 个文件")
    for mt, fp in files[:8]:
        import time as _t
        print(f"   {_t.strftime('%H:%M:%S', _t.localtime(mt))} {os.path.getsize(fp):>9} {fp}")
