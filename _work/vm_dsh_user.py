import subprocess, sys, time, json, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
def ps(cmd, t=120):
    r = subprocess.run(["powershell","-NoProfile","-Command",cmd], capture_output=True, text=True, timeout=t, encoding="utf-8", errors="replace")
    return ((r.stdout or "")+(r.stderr or "")).strip()

print("--- 起 DSH（HPCT 身份，走现成 bat）---")
print(ps("Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c C:\\qq-bridge\\start-dshweb.bat'} | ForEach-Object { 'ret=' + $_.ReturnValue + ' pid=' + $_.ProcessId }"))
time.sleep(28)
print("\n--- dshweb.out ---")
print(open(r"C:\qq-bridge\logs\dshweb.out", encoding="utf-8", errors="replace").read()[-260:])
print("\n--- 进程属主 ---")
print(ps("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match 'runtime\\\\cli\\\\bin' -or $_.CommandLine -like '*bridge.js*') } | ForEach-Object { $o = Invoke-CimMethod -InputObject $_ -MethodName GetOwner; 'pid=' + $_.ProcessId + ' owner=' + $o.User + ' name=' + $_.Name }"))
print("\n--- preset 列表 ---")
tok = open(r"C:\qq-bridge\state\console-token", encoding="utf-8").read().strip()
for attempt in range(3):
    try:
        with urllib.request.urlopen("http://127.0.0.1:3100/api/presets?token="+tok, timeout=10) as r:
            d = json.loads(r.read().decode("utf-8","replace"))
        ids = [p.get("id") for p in (d.get("presets") or [])]
        print("  attempt", attempt+1, "presets:", ids, "| hades-qa:", "hades-qa" in ids)
        if ids: break
    except Exception as e:
        print("  EXC", e)
    time.sleep(8)
