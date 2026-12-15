import os, io, sys, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

S = r"D:\hades-kb\raw\hades2\Scripts"
print("=== RoomSets.lua 330-400 ===")
lines = open(os.path.join(S,"RoomSets.lua"), encoding="utf-8", errors="replace").read().split("\n")
for i in range(329, min(len(lines), 400)):
    print(f"{i+1:5d}| {lines[i][:140]}")

print()
print("=== 找 DSH 日志 ===")
cands = []
for base in (os.environ.get("APPDATA",""), os.environ.get("LOCALAPPDATA",""),
             r"C:\Users\HPCT\.dsh", r"C:\Users\HPCT\AppData\Roaming"):
    if not base or not os.path.isdir(base): continue
    for root, dirs, files in os.walk(base):
        depth = root[len(base):].count(os.sep)
        if depth > 3: 
            dirs[:] = []
            continue
        for f in files:
            if f.endswith(".log") and ("dsh" in root.lower() or "deepseek" in root.lower()):
                cands.append(os.path.join(root, f))
for c in cands[:12]:
    print("  ", c, os.path.getsize(c))
if not cands:
    print("   未找到 .log；列出 .dsh 顶层：")
    for f in sorted(os.listdir(r"C:\Users\HPCT\.dsh")):
        p = os.path.join(r"C:\Users\HPCT\.dsh", f)
        print("     ", f, "<DIR>" if os.path.isdir(p) else os.path.getsize(p))
