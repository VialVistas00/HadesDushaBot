import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 队列 ===")
print(run("squeue -u $USER -o '%.8i %.14j %.8T %.10M %.12R' 2>&1") or "(空)")

print("\n=== 模型进度 ===")
s = run("du -sm ~/models/Qwen2.5-7B-Instruct ~/models/Qwen2.5-3B-Instruct 2>/dev/null")
print(s)
for line in s.splitlines():
    parts = line.split()
    if len(parts) == 2:
        mb = int(parts[0]); name = parts[1].split('/')[-1]
        total = 15600 if '7B' in name else 6200
        print("   %-24s %5d MB / ~%d MB  (%d%%)" % (name, mb, total, mb*100//total))

print("\n=== 下载作业日志（尾 6 行）===")
print(run("ls -t ~/hades-dl-*.log 2>/dev/null | head -1 | xargs tail -6 2>/dev/null")[:700])

print("\n=== 已完整落盘的文件 ===")
print(run("ls -la ~/models/Qwen2.5-3B-Instruct/*.safetensors ~/models/Qwen2.5-7B-Instruct/*.safetensors 2>/dev/null | awk '{print $5, $9}'")[:600])

print("\n=== 磁盘 ===")
print(run("df -h /home | tail -1"))
c.close()
