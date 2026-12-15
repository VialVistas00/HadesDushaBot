import os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=200):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()

print("=== 语法检查 ===")
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe -c "import ast;ast.parse(open(r\'D:\\models\\hades_service.py\',encoding=\'utf-8\').read());print(\'OK\')" 2>&1')[:300])

print("\n=== 启动 ===")
print(run('schtasks /run /tn HadesSvc 2>&1', t=60))
for i in range(24):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    if "\"ok\"" in r:
        print("[%3ds] %s" % ((i+1)*10, r[:90]))
        break
    if i % 3 == 0:
        print("[%3ds] 加载中…" % ((i+1)*10))
c.close()
