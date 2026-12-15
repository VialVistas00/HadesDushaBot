import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=30):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("--- 下载进程 ---")
print(run("ps aux | grep -E '[s]napshot_download' | wc -l"))
print("--- 进度 ---")
print(run("du -sm ~/models/* 2>/dev/null"))
print("--- 环境验证（最终版）---")
print(run("~/.venv-hades/bin/python -c \"import torch,transformers,peft;print('torch',torch.__version__,'cuda',torch.cuda.is_available());print('tf',transformers.__version__,'peft',peft.__version__)\""))
print("--- 磁盘 ---")
print(run("df -h /home | tail -1"))
c.close()
