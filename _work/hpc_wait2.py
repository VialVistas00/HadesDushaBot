import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
for i in range(30):
    log = run("tail -2 ~/hades_setup.log")
    last = log.splitlines()[-1][:100] if log else ""
    print("[%3ds] %s" % (i*25, last))
    if "READY" in log or "FAILED" in log:
        break
    time.sleep(25)
print("\n=== 收尾日志 ===")
print(run("tail -22 ~/hades_setup.log")[:1800])
print("\n=== venv 体积 / 磁盘 ===")
print(run("du -sh ~/.venv-hades 2>/dev/null; df -h /home | tail -1"))
c.close()
