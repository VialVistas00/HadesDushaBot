import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=600):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 四层验证（加载模型约 30 秒）===")
print(run("cd ~/hades/train && source ~/.venv-hades/bin/activate && "
          "HADES_ADAPTER=$HOME/hades/train/out/hades-lora-v2 python verify_v2.py 2>&1 | grep -vE 'Loading|Warning|warn' ", 900))
c.close()
