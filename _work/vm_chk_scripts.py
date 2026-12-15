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
print("=== venv Scripts 里有什么 ===")
print(run("dir D:\\venvs\\hades-infer\\Scripts /b 2>nul"))
print("\n=== venv python 能用吗 ===")
print(run("D:\\venvs\\hades-infer\\Scripts\\python.exe -V 2>&1"))
print("\n=== 有 pip 吗 ===")
print(run("D:\\venvs\\hades-infer\\Scripts\\python.exe -m pip --version 2>&1 | head -2"))
c.close()
