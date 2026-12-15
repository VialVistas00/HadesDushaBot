import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("--- sinfo gres ---")
print(run("sinfo -o '%P %G %c %m %t' 2>&1 | head -6"))
print("--- scontrol show node ---")
print(run("scontrol show node hzcu-hpct 2>&1 | grep -E 'Gres|CPU|RealMemory' | head -5"))
print("--- 当前用户任务 ---")
print(run("squeue -u $USER 2>&1 | head -4"))
c.close()
