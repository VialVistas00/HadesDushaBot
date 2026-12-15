import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(x, t=180):
    _, o, e = c.exec_command(x, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 服务状态 ===")
print(run('curl -s --max-time 5 http://127.0.0.1:8090/health'))
print("\n=== 端口监听 ===")
print(run('netstat -ano | findstr ":8090"'))
print("\n=== 显存占用（服务是否用了 GPU）===")
print(run('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'))
print("\n=== 内存占用 ===")
print(run('powershell -NoProfile -Command "Get-Process python -EA SilentlyContinue | Sort-Object WorkingSet64 -Descending | Select-Object -First 3 | ForEach-Object { $_.Id.ToString() + \'  \' + [math]::Round($_.WorkingSet64/1MB,0) + \' MB\' }"'))
print("\n=== bot 原有服务仍在 ===")
print(run('netstat -ano | findstr ":8137 :3000 :3100" | findstr LISTENING'))
c.close()
