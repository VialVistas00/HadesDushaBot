import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=25):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("--- 进程 ---")
print(run("ps aux | grep -E 'hades_setup|pip install' | grep -v grep | head -5") or "(没在跑)")
print("--- 日志 ---")
print(run("ls -la ~/hades_setup.log 2>/dev/null; tail -12 ~/hades_setup.log 2>/dev/null") or "(无日志)")
print("--- venv ---")
print(run("ls -d ~/.venv-hades 2>/dev/null && du -sh ~/.venv-hades 2>/dev/null || echo '(未建)'"))
c.close()
