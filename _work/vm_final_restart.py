import json, subprocess, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
def ps(cmd, t=120):
    r = subprocess.run(["powershell","-NoProfile","-Command",cmd], capture_output=True, text=True, timeout=t, encoding="utf-8", errors="replace")
    return ((r.stdout or "")+(r.stderr or "")).strip()

print("--- 停 bridge ---")
print(ps("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | Where-Object { $_.CommandLine -like '*bridge.js*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; 'killed ' + $_.ProcessId }"))
time.sleep(4)

print("\n--- 起 bridge（HPCT）---")
print(ps("Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c \"cd /d C:\\qq-bridge && node src\\bridge.js >> C:\\qq-bridge\\logs\\bridge.stdout 2>&1\"'} | ForEach-Object { 'ret=' + $_.ReturnValue + ' pid=' + $_.ProcessId }"))
time.sleep(22)

print("\n--- bridge.log 尾部 ---")
lines = open(r"C:\qq-bridge\state\bridge.log", encoding="utf-8", errors="replace").read().splitlines()
for l in lines[-12:]:
    print("  ", l[:180])

print("\n--- preset ---")
tok = open(r"C:\qq-bridge\state\console-token", encoding="utf-8").read().strip()
with urllib.request.urlopen("http://127.0.0.1:3100/api/presets?token="+tok, timeout=10) as r:
    d = json.loads(r.read().decode("utf-8","replace"))
print("  ", [p.get("id") for p in (d.get("presets") or [])])

print("\n--- 三方健康 ---")
for name, url in (("kb 8137","http://127.0.0.1:8137/health"),("dsh 3080","http://127.0.0.1:3080/")):
    try:
        with urllib.request.urlopen(url, timeout=6) as r: print(f"   {name}: {r.status}")
    except Exception as e: print(f"   {name}: {type(e).__name__} (401=活着需鉴权)")
