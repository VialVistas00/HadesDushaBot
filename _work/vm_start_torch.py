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
print("启动:", run('powershell -NoProfile -Command "Start-Process -FilePath \'C:\\Users\\HPCT\\vm_install_torch.bat\' -WindowStyle Hidden; Start-Sleep 2; \'launched\'"', t=30))
time.sleep(45)
print("\n=== 进度（45s 后）===")
print(run("powershell -NoProfile -Command \"$s=(Get-ChildItem D:\\venvs\\hades-infer\\Lib\\site-packages -Recurse -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum; 'site-packages ' + [math]::Round($s/1MB,0) + ' MB'\"", t=60))
print(run("type D:\\venvs\\torch.log 2>nul", t=30)[-400:])
c.close()
