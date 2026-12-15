import os, io, sys, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
B = r"C:\qq-bridge"
print("=== 顶层文件 ===")
for f in sorted(os.listdir(B)):
    p = os.path.join(B, f)
    print(" ", f, ("<DIR>" if os.path.isdir(p) else os.path.getsize(p)))

print()
print("=== 含 preset 的配置 ===")
for f in os.listdir(B):
    p = os.path.join(B, f)
    if not os.path.isfile(p) or os.path.getsize(p) > 2_000_000:
        continue
    if not f.lower().endswith((".json", ".js", ".yml", ".yaml", ".ini", ".txt", ".env")):
        continue
    try:
        t = open(p, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    if "preset" in t.lower():
        for m in re.finditer(r".{0,90}preset.{0,90}", t, re.I):
            print(f"  {f}: …{m.group(0).strip()}…")
