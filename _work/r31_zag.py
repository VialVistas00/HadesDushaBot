import os, io, sys, time, subprocess, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

print("=== 进程启动时间 ===")
out = subprocess.run(["powershell","-NoProfile","-Command",
  "Get-Process -Name node,python,'DeepSeek Harness' -ErrorAction SilentlyContinue | "
  "Select-Object Name,Id,StartTime | Sort-Object StartTime | Format-Table -AutoSize | Out-String -Width 120"],
  capture_output=True, timeout=40)
print((out.stdout or b"").decode("utf-8","replace"))

print("=== preset patch 文件时间 ===")
base = r"C:\Users\HPCT\.dsh\profiles"
for d in (os.path.join(base,"node_modules","qq-agent-presets","presets"),):
    for f in sorted(os.listdir(d)):
        if f.endswith(".patch.yml"):
            p = os.path.join(d,f)
            print(f'  {f:24s} mtime={time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p)))} size={os.path.getsize(p)}')

print()
print("=== hades2 里 Zagreus 相关房间/遭遇 ===")
S = r"D:\hades-kb\raw\hades2\Scripts"
for fn in ("RoomData.lua","RoomData-Zagreus.lua","EncounterData.lua","RoomDataHouse.lua"):
    pass
hits = 0
for fn in sorted(os.listdir(S)):
    if not fn.endswith(".lua"): continue
    p = os.path.join(S, fn)
    t = open(p, encoding="utf-8", errors="replace").read()
    if "Zagreus" not in t: continue
    for m in re.finditer(r"^.*Zagreus.*$", t, re.M):
        line = m.group(0).strip()
        if re.search(r"Room|Encounter|Biome|Chance|Force", line, re.I):
            ln = t[:m.start()].count("\n") + 1
            print(f"  {fn}:{ln}  {line[:150]}")
            hits += 1
            if hits > 35:
                break
    if hits > 35:
        break
