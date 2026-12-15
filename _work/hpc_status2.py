import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 队列 ===")
print(run("squeue -u $USER -o '%.8i %.14j %.8T %.10M' 2>&1") or "(空)")
print("\n=== 模型目录 ===")
print(run("du -sm ~/models/Qwen2.5-* 2>/dev/null"))
print("\n=== 3B 是否完整（有 .incomplete 就是没下完）===")
print(run("ls ~/models/Qwen2.5-3B-Instruct/ 2>/dev/null | grep -c incomplete; echo '---'; ls -la ~/models/Qwen2.5-3B-Instruct/*.safetensors 2>/dev/null | awk '{print $5, $9}'"))
print("\n=== 训练产物 ===")
print(run("ls -la ~/hades-train/out/ 2>/dev/null | head -6; ls ~/hades-train/slurm-*.log 2>/dev/null | tail -3"))
print("\n=== GPU ===")
print(run("nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader"))
c.close()
