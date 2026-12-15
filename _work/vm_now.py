import os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== health ===")
print(run('curl -s --max-time 8 http://127.0.0.1:8090/health') or "(无响应)")
print("\n=== 8090 ===")
print(run('netstat -ano | findstr ":8090"') or "(未监听)")
print("\n=== python 进程 ===")
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"name=\'python.exe\'\" | ForEach-Object { $_.ProcessId.ToString() + \'  \' + $_.CommandLine.Substring(0,[Math]::Min(60,$_.CommandLine.Length)) }"'))
print("\n=== 日志最后 5 行 ===")
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 5"'))
c.close()
