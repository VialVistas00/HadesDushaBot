import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 磁盘现状（转 GGUF 要临时空间）===")
print(run("df -h /home | tail -1; du -sh ~/models/Qwen2.5-7B-Instruct ~/hades/train/out/hades-lora-v3 2>/dev/null"))
print("\n=== 转换工具链是否具备 ===")
print("git:  ", run("which git || echo 无"))
print("cmake:", run("which cmake || echo 无"))
print("make: ", run("which make || echo 无"))
print("gcc:  ", run("gcc --version 2>/dev/null | head -1 || echo 无"))
print("\n=== 3B 模型（也下好了，可作备选）===")
print(run("du -sm ~/models/Qwen2.5-3B-Instruct 2>/dev/null"))
c.close()
