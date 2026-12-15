import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("进度:", run("tr '\\r' '\\n' < ~/hades/train/slurm-555.err | grep -E '[0-9]+/186' | tail -1"))
print("资源:", run("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader"))
print("CPU负载:", run("uptime | sed 's/.*load average: //'"))
print("进程:", run("ps -o pid,pcpu,pmem,etime -p $(pgrep -f train_qlora | head -1) 2>/dev/null | tail -1"))
c.close()
