import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
for i in range(20):
    log = run("tail -3 ~/hades_setup.log")
    done = "READY" in log
    print("[%3ds] %s" % (i*20, log.splitlines()[-1][:110] if log else ""))
    if done: break
    time.sleep(20)
print("\n=== 最终日志（尾 25 行）===")
print(run("tail -25 ~/hades_setup.log")[:2000])
c.close()
