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
print("=== D:\\venvs 目录 ===")
print(run("dir D:\\venvs /b 2>nul"))
print("\n=== log 文件是否存在 / 大小 ===")
print(run("dir D:\\venvs\\*.log 2>nul") or "(没有 log)")
print("\n=== venv python 还能用吗 ===")
print(run("D:\\venvs\\hades-infer\\Scripts\\python.exe -V 2>&1"))
print("\n=== site-packages 大小 ===")
print(run("powershell -NoProfile -Command \"$s=(Get-ChildItem D:\\venvs\\hades-infer\\Lib\\site-packages -Recurse -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum; [math]::Round($s/1MB,0)\""))
print("\n=== 有没有残留 pip 进程 ===")
print(run("powershell -NoProfile -Command \"Get-CimInstance Win32_Process -Filter \\\"name='python.exe'\\\" | ForEach-Object { $_.ProcessId.ToString() + ' ' + $_.CommandLine.Substring(0,[Math]::Min(70,$_.CommandLine.Length)) }\"") or "(无)")
c.close()
