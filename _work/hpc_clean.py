import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 删除前确认路径与内容 ===")
print(run("ls -d /home/cyp/hades/train/out/*/ 2>/dev/null"))
print(run("du -sh /home/cyp/hades/train/out/* 2>/dev/null"))
print("\n=== v3 内容确认（要保留的）===")
print(run("ls /home/cyp/hades/train/out/hades-lora-v3/ | head -8"))
print("  adapter 大小:", run("du -h /home/cyp/hades/train/out/hades-lora-v3/adapter_model.safetensors | cut -f1"))

print("\n=== 执行删除 v1 / v2 ===")
print(run("rm -rf /home/cyp/hades/train/out/hades-lora /home/cyp/hades/train/out/hades-lora-v2 && echo '已删除 v1 与 v2'"))
print("\n=== 删除后 ===")
print(run("du -sh /home/cyp/hades/train/out/* 2>/dev/null"))
print(run("df -h /home | tail -1"))
c.close()
