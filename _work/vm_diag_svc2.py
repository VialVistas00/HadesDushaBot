import os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import paramiko
c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("192.168.122.129", port=22, username="HPCT",
          key_filename=os.path.expanduser("~/.ssh/hades_kb_ed25519"),
          timeout=20, allow_agent=False, look_for_keys=False)
def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode("utf-8","replace")+e.read().decode("utf-8","replace")).strip()
print("=== 语法检查 ===")
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe -c "import ast;ast.parse(open(r\'D:\\models\\hades_service.py\',encoding=\'utf-8\').read());print(\'OK\')" 2>&1')[:500])
print("\n=== 服务日志尾 ===")
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log -Tail 12"')[:1200])
print("\n=== 8090 ===")
print(run('netstat -ano | findstr ":8090"') or "(未监听)")
print("\n=== torch 下载进度 ===")
print(run('powershell -NoProfile -Command "if(Test-Path D:\\venvs\\wheels\\torch-cu124.whl){[math]::Round((Get-Item D:\\venvs\\wheels\\torch-cu124.whl).Length/1MB,0).ToString()+\' MB\'}else{\'还没开始\'}"'))
c.close()
