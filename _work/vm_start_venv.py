import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=__import__("os").path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
# 用 Start-Process 脱离 SSH 会话启动
cmd = ('powershell -NoProfile -Command "'
       'Start-Process -FilePath \'C:\\Users\\HPCT\\vm_setup_venv.bat\' -WindowStyle Hidden; '
       'Start-Sleep -Seconds 3; \'launched\'"')
print("启动:", run(cmd, t=30))
import time
time.sleep(15)
print("\n=== 日志 ===")
print(run("type D:\\venvs\\setup.log 2>nul", t=30) or "(日志还没内容)")
c.close()
