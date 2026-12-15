import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

print("=== qq-tool-restrict 守卫文件 ===")
base = r"C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets"
if os.path.isdir(base):
    for f in sorted(os.listdir(base)):
        p = os.path.join(base, f)
        print("  ", f, ("<DIR>" if os.path.isdir(p) else os.path.getsize(p)))
else:
    print("  !! 缺目录", base)

print()
print("=== hades2: BossZagreus01 房间与出现条件 ===")
S = r"D:\hades-kb\raw\hades2\Scripts"
files = [f for f in sorted(os.listdir(S)) if f.endswith(".lua")]
for key in ("BossZagreus01", "ZagreusContract", "ZagContractDestinationId"):
    print("-" * 60); print("###", key)
    n = 0
    for fn in files:
        t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
        if key not in t: continue
        for m in re.finditer(re.escape(key), t):
            ln = t[:m.start()].count("\n") + 1
            line = t.split("\n")[ln - 1].strip()
            print(f"  {fn}:{ln}  {line[:150]}")
            n += 1
            if n >= 12: break
        if n >= 12: break
