import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== pip 临时下载量（判断进度）===")
print(run('powershell -NoProfile -Command "Get-ChildItem $env:TEMP -Directory -Filter \'pip-*\' -ErrorAction SilentlyContinue | ForEach-Object { $s=(Get-ChildItem $_.FullName -Recurse -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum; if($s -gt 1MB){ $_.Name + \' = \' + [math]::Round($s/1MB,0) + \' MB\' } }"'))
print("\n=== 有没有 pip 进程 ===")
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -match \'pip\' } | Select-Object ProcessId | Format-Table -AutoSize"'))
print("\n=== venv site-packages 是否已经在增长 ===")
print(run('powershell -NoProfile -Command "$s=(Get-ChildItem D:\\venvs\\hades-infer\\Lib\\site-packages -Recurse -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum; \'site-packages = \' + [math]::Round($s/1MB,0) + \' MB\'"'))
c.close()
