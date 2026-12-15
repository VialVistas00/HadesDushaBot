import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(x, t=60):
    _, o, e = c.exec_command(x, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== stderr ===")
print(run("type D:\\venvs\\dl_stderr.log 2>nul") or "(空)")
print("\n=== stdout ===")
print(run("type D:\\venvs\\dl_stdout.log 2>nul") or "(空)")
print("\n=== dl_torch.log ===")
print(run("type D:\\venvs\\dl_torch.log 2>nul") or "(空)")
print("\n=== wheels 目录 ===")
print(run("dir D:\\venvs\\wheels 2>nul") or "(没有)")
c.close()
