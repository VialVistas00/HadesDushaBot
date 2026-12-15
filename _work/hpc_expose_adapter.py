import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
# 把 adapter 拷进 models 目录，让它走同一个 HTTP 服务暴露出去
print(run("cp -r ~/hades/train/out/hades-lora-v3 ~/models/hades-lora-v3 2>&1; rm -rf ~/models/hades-lora-v3/checkpoint-* ; ls ~/models/hades-lora-v3"))
c.close()
