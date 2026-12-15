import sys, os, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=900):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

# 等训练结束
for i in range(20):
    st = run("squeue -u $USER -h -o '%T'").strip() or "结束"
    if st == "结束":
        break
    time.sleep(30)
print("训练结束，最终摘要：")
print(run("grep -E 'train_runtime|train_loss|adapter 已保存' ~/hades/train/slurm-v3-559.log 2>/dev/null"))

print("\n\n=== v3 四层验证 ===")
print(run("cd ~/hades/train && source ~/.venv-hades/bin/activate && "
          "HADES_ADAPTER=$HOME/hades/train/out/hades-lora-v3 python verify_v3.py 2>&1 "
          "| grep -vE 'Loading|Warning|warn|warn_once' ", 900))
c.close()
