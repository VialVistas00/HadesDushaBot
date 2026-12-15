import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 日志 ===")
print(run("cat /tmp/httpsrv.log 2>/dev/null") or "(空)")
print("\n=== 前台试跑 5 秒看报错 ===")
print(run("cd ~/hades && timeout 5 python3 hpc_http_srv.py 2>&1 | head -10", t=20))
print("\n=== 8899 端口是否被占 ===")
print(run("ss -tlnp 2>/dev/null | grep 8899 || echo '未监听'"))
c.close()
