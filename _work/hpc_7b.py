import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="REDACTED_PLACEHOLDER", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 7B 各分片状态 ===")
print(run("ls -la ~/models/Qwen2.5-7B-Instruct/*.safetensors* 2>/dev/null | awk '{printf \"%8.0f MB  %s\\n\", $5/1048576, $9}'"))
print("\n=== 总计 ===")
print(run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1"))
print("\n=== 实时速度（20 秒）===")
a = int(run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1") or 0)
time.sleep(20)
b = int(run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1") or 0)
sp = (b-a)/20.0
print("  %d MB -> %d MB   %.2f MB/s" % (a, b, sp))
left = 15600 - b
print("  剩余约 %d MB，按当前速度还需 %.0f 分钟" % (left, left/sp/60 if sp > 0 else -1))
print("\n=== 下载进程 ===")
print(run("ps -o pid,etime,cmd -p $(pgrep -f hpc_dl_modelscope | head -1) 2>/dev/null") or "(进程不在了)")
c.close()
