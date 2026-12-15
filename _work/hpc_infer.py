import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 完整推理验证 ===")
print(run("sed -n '/adapter 已保存/,$p' ~/hades/train/slurm-557.log 2>/dev/null")[:2500])
print("\n=== adapter 产物 ===")
print(run("ls -la ~/hades/train/out/hades-lora/ 2>/dev/null | head -8"))
c.close()
