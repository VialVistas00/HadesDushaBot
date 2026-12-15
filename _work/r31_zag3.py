import os, io, sys, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

print("=== RoomDataC.lua 前 45 行 ===")
p = r"D:\hades-kb\raw\hades2\Scripts\RoomDataC.lua"
lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
for i in range(0, 45):
    print(f"{i+1:5d}| {lines[i][:140]}")

print()
print("=== 哪些 room 引用 BossZagreus01 ===")
S = r"D:\hades-kb\raw\hades2\Scripts"
for fn in sorted(os.listdir(S)):
    if not fn.startswith("RoomData"): continue
    t = open(os.path.join(S, fn), encoding="utf-8", errors="replace").read()
    if "BossZagreus01" not in t: continue
    for m in re.finditer("BossZagreus01", t):
        ln = t[:m.start()].count("\n") + 1
        print(f"  {fn}:{ln}  {t.split(chr(10))[ln-1].strip()[:140]}")

print()
print("=== EncounterData_Boss.lua 1572 附近 ===")
p = os.path.join(S, "EncounterData_Boss.lua")
lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
for i in range(1571, 1610):
    print(f"{i+1:5d}| {lines[i][:150]}")

print()
print("=== DSH 日志里 qq-chat / preset 相关 ===")
for d in (r"C:\Users\HPCT\.dsh\logs", r"C:\Users\HPCT\.dsh\profiles\web\logs"):
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d))[-6:]:
        fp = os.path.join(d, f)
        if not os.path.isfile(fp): continue
        t = open(fp, encoding="utf-8", errors="ignore").read()
        hits = [l for l in t.split("\n") if "qq-chat" in l or "preset" in l.lower()]
        if hits:
            print(f"--- {fp} ({len(hits)} 命中)")
            for l in hits[-6:]:
                print("   ", l.strip()[:170])
