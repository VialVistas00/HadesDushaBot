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
print("=== wheel 下载量 ===")
print(run('powershell -NoProfile -Command "Get-ChildItem $env:TEMP -Recurse -Filter \'torch*.whl\' -EA SilentlyContinue | Sort-Object Length -Descending | Select-Object -First 1 | ForEach-Object { [math]::Round($_.Length/1MB,0).ToString() + \' MB / 2532 MB\' }"'))
print("\n=== site-packages ===")
print(run('powershell -NoProfile -Command "$s=(Get-ChildItem D:\\venvs\\hades-infer\\Lib\\site-packages -Recurse -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum; [math]::Round($s/1MB,0).ToString() + \' MB\'"'))
print("\n=== torch 能 import 了吗 ===")
print(run('D:\\venvs\\hades-infer\\Scripts\\python.exe -c "import torch;print(torch.__version__)" 2>&1')[:200])
c.close()
