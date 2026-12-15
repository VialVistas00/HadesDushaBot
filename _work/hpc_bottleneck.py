import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== GPU 详细状态（是否降频/功耗墙）===")
print(run("nvidia-smi --query-gpu=utilization.gpu,utilization.memory,memory.used,temperature.gpu,power.draw,clocks.sm,clocks.max.sm --format=csv,noheader"))
print("\n=== 是否有 swap 在用（内存压力）===")
print(run("free -m | tail -3"))
print("\n=== 进程 IO / CPU ===")
print(run("ps -o pid,pcpu,pmem,rss,stat,etime -p $(pgrep -f train_qlora | head -1) 2>/dev/null"))
print("\n=== 单个 step 的耗时构成（看 dataloader 是否卡）===")
print(run("tr '\\r' '\\n' < ~/hades/train/slurm-556.err | grep -E '/186' | tail -3"))
print("\n=== 训练配置实际生效值 ===")
print(run("sed -n '80,100p' ~/hades/train/train_qlora.py"))
c.close()
