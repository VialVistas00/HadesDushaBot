import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== pip 临时目录（下载中的 wheel）===")
print(run('powershell -NoProfile -Command "Get-ChildItem $env:TEMP -Recurse -Filter \'*.whl\' -EA SilentlyContinue | Sort-Object Length -Descending | Select-Object -First 3 | ForEach-Object { [math]::Round($_.Length/1MB,0).ToString() + \' MB  \' + $_.Name.Substring(0,[Math]::Min(50,$_.Name.Length)) }"'))
print("\n=== site-packages（装完后才会涨）===")
print(run('powershell -NoProfile -Command "$s=(Get-ChildItem D:\\venvs\\hades-infer\\Lib\\site-packages -Recurse -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum; [math]::Round($s/1MB,0).ToString() + \' MB\'"'))
print("\n=== pip 进程还活着吗 ===")
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -match \'pip install torch\' } | ForEach-Object { \'pid \' + $_.ProcessId }"') or "(没找到，可能已结束)")
c.close()
