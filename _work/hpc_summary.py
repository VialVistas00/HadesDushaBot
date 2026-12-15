import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 三代 adapter 对比 ===")
print(run("du -sh ~/hades/train/out/hades-lora* 2>/dev/null"))
print("\n=== v3 训练摘要 ===")
print(run("grep -E 'train_runtime|train_loss' ~/hades/train/slurm-v3-559.log"))
print("\n=== 资源回收情况 ===")
print(run("squeue -u $USER -o '%.8i %.10j %.8T'") or "(队列空)")
print(run("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader"))
print("\n=== 磁盘 ===")
print(run("df -h /home | tail -1"))
c.close()
