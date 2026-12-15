import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print(run('powershell -NoProfile -Command "if(Test-Path D:\\venvs\\wheels\\torch-cu124.whl){([math]::Round((Get-Item D:\\venvs\\wheels\\torch-cu124.whl).Length/1MB,0)).ToString()+\' MB / 2415 MB\'}else{\'还没开始\'}"'))
c.close()
