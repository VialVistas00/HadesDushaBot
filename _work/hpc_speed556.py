import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

def it_speed():
    r = run("tr '\\r' '\\n' < ~/hades/train/slurm-556.err 2>/dev/null | grep -E '/186.*it' | tail -1")
    import re
    m = re.search(r'(\d+)/186 \[([\d:]+)<([\d:]+),\s+([\d.]+)s/it\]', r)
    return m.groups() if m else None

for i in range(10):
    time.sleep(30)
    s = it_speed()
    if s:
        print("[%4ds] 步数=%s 已用=%s 剩余=%s 速度=%ss/it" % ((i+1)*30, s[0], s[1], s[2], s[3]))
    else:
        print("[%4ds] 还在加载模型…" % ((i+1)*30))
    if s and int(s[0]) >= 25:
        break

print("\n=== 资源 ===")
print(run("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader"))
print("负载:", run("uptime | sed 's/.*load average: //'"))
print("worker 进程数:", run("pgrep -fc train_qlora"))
c.close()
