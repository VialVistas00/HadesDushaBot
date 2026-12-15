import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
# 1) 先停虚拟机里卡住的 pip
v = paramiko.SSHClient(); v.set_missing_host_key_policy(paramiko.AutoAddPolicy())
v.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
v.exec_command("taskkill /F /PID 79932 /T 2>nul & taskkill /F /PID 127324 /T 2>nul & echo killed")
import time; time.sleep(2)
v.close()
print("已停虚拟机 pip")

# 2) 宿主上下载 Windows 版 torch wheel
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=900):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("\n=== 宿主下载 win_amd64 / py313 的 torch cu124 ===")
print(run("mkdir -p /tmp/torchwin && cd /tmp/torchwin && "
          "python3 -m pip download torch --index-url https://download.pytorch.org/whl/cu124 "
          "--platform win_amd64 --python-version 313 --only-binary=:all: -d . 2>&1 | tail -8", t=900))
print("\n=== 下到的东西 ===")
print(run("ls -lh /tmp/torchwin/ | awk '{print $5, $9}'"))
c.close()
