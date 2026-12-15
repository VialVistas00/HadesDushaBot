import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== venv 目录状态 ===")
print(run("dir D:\\venvs\\hades-infer 2>nul") or "(目录不存在或空)")
print("\n=== 有没有 python 进程在跑 ===")
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=''python.exe''\\" | Select-Object ProcessId,@{n=\'cmd\';e={$_.CommandLine.Substring(0,[Math]::Min(90,$_.CommandLine.Length))}} | Format-Table -AutoSize -Wrap"'))
print("\n=== 日志大小/时间 ===")
print(run("dir D:\\venvs\\setup.log 2>nul"))
c.close()
