import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 队列 ===")
print(run("squeue -u $USER -o '%.8i %.12j %.8T %.8M'"))
print("\n=== loss 记录 ===")
print(run("grep -E \"'loss'|loss\" ~/hades/train/slurm-555.log 2>/dev/null | tail -8") or "(还没有 loss 行)")
print("\n=== 显存占用 ===")
print(run("nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader"))
print("\n=== 进度条 ===")
print(run("tr '\\r' '\\n' < ~/hades/train/slurm-555.err 2>/dev/null | grep -E '[0-9]+/186' | tail -2"))
print("\n=== stderr 有无真实错误 ===")
print(run("grep -iE 'error|exception|out of memory|nan' ~/hades/train/slurm-555.err 2>/dev/null | head -4") or "(无)")
c.close()
