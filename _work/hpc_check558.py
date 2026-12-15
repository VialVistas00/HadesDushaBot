import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 队列 ===")
print(run("squeue -u $USER -o '%.8i %.10j %.8T %.10M'") or "(空)")
print("\n=== 训练日志尾部 ===")
print(run("cat ~/hades/train/slurm-v2-558.log 2>/dev/null | tail -30")[:2500])
print("\n=== adapter 产物 ===")
print(run("ls -la ~/hades/train/out/hades-lora-v2/ 2>/dev/null | head -8"))
print("\n=== 最终进度 ===")
print(run("tr '\\r' '\\n' < ~/hades/train/slurm-v2-558.err 2>/dev/null | grep -E 's/it' | tail -2"))
c.close()
