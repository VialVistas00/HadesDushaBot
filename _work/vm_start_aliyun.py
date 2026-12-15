import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
# 用 wmic/pythonw 脱离会话启动，写到日志
cmd = ('powershell -NoProfile -Command "'
       'Start-Process -FilePath \'C:\\Users\\HPCT\\tools\\python\\python.exe\' '
       '-ArgumentList \'C:\\Users\\HPCT\\vm_get_torch_aliyun.py\' '
       '-WindowStyle Hidden -RedirectStandardOutput D:\\venvs\\dl_stdout.log '
       '-RedirectStandardError D:\\venvs\\dl_stderr.log; Start-Sleep 3; \'launched\'"')
_, o, e = c.exec_command(cmd, timeout=40)
print("启动:", (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip())
time.sleep(30)
def run(x, t=60):
    _, o2, e2 = c.exec_command(x, timeout=t)
    return (o2.read().decode("utf-8","replace")+e2.read().decode("utf-8","replace")).strip()
print("\n=== 日志 ===")
print(run("type D:\\venvs\\dl_torch.log 2>nul") or "(还没写)")
print("\n=== 进程 ===")
print(run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -match \'torch_aliyun\' } | ForEach-Object { \'pid \' + $_.ProcessId }"') or "(没在跑)")
c.close()
