import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 548 的结局 ===")
print(run("sacct -j 548 --format=JobID,JobName,State,ExitCode,Elapsed,MaxRSS 2>&1 | head -6"))
print("\n=== 548 日志尾 ===")
print(run("ls -t ~/hades-dl-*.log 2>/dev/null | head -1 | xargs tail -14 2>/dev/null")[:1200])
print("\n=== 有没有下载进程还活着 ===")
print(run("ps aux | grep -E '[s]napshot|[m]odelscope' | head -5") or "(无)")
print("\n=== 10 秒内 7B 还在涨吗 ===")
a = run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1")
time.sleep(10)
b = run("du -sm ~/models/Qwen2.5-7B-Instruct | cut -f1")
print("  7B: %s MB -> %s MB" % (a, b))
c.close()
