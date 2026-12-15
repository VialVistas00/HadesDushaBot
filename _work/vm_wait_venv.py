import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko, os
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
for i in range(24):
    time.sleep(30)
    log = run("type D:\\venvs\\setup.log 2>nul")
    lines = [l for l in log.splitlines() if l.strip()]
    last = lines[-1][:110] if lines else "(空)"
    print("[%2dm] %s" % ((i+1)//2 if (i+1)%2==0 else (i+1)//2, last))
    if "READY" in log or "FAILED" in log:
        break
print("\n=== 完整日志尾部 ===")
print(run("type D:\\venvs\\setup.log 2>nul")[-1500:])
c.close()
