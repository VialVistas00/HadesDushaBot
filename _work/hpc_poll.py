import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("--- torch 安装进度 ---")
print(run("tail -4 ~/hades_setup.log"))
print("--- 是否还在装 ---")
print(run("ps aux | grep -c '[p]ip install'"))
print("--- 磁盘 ---")
print(run("df -h /home | tail -1"))
c.close()
