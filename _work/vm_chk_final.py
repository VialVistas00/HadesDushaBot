import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== torch 安装日志尾部 ===")
print(run("type D:\\venvs\\torch.log 2>nul")[-1200:])
print("\n=== venv 里装了什么 ===")
print(run("D:\\venvs\\hades-infer\\Scripts\\python.exe -m pip list 2>nul | findstr /i \"torch transformers peft accelerate fastapi uvicorn\""))
print("\n=== GPU 可用性 ===")
print(run("D:\\venvs\\hades-infer\\Scripts\\python.exe -c \"import torch;print('torch',torch.__version__);print('cuda',torch.cuda.is_available());print('dev',torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-')\" 2>&1"))
c.close()
