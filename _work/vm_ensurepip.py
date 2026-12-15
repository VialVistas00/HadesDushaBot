import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
PY = r"D:\venvs\hades-infer\Scripts\python.exe"
print("=== 单独跑 ensurepip（最多等 4 分钟）===")
print(run(PY + " -m ensurepip --upgrade 2>&1", t=300)[-600:])
print("\n=== 验证 pip ===")
print(run(PY + " -m pip --version 2>&1", t=60))
c.close()
