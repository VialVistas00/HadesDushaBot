# -*- coding: utf-8 -*-
"""给服务加请求日志，看 DSH 实际发来的 messages 是什么。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 在 chat() 里加详细日志：完整打印收到的 messages
old = '''def chat(req: ChatReq):
    cid = "chatcmpl-hades-%d" % int(time.time() * 1000)'''
new = '''def chat(req: ChatReq):
    cid = "chatcmpl-hades-%d" % int(time.time() * 1000)
    # 调试：把收到的每条消息 role + 前 300 字打出来，看清 DSH 到底发了什么
    try:
        with open(r"D:\\models\\req_dump.log", "a", encoding="utf-8") as _f:
            _f.write("\\n===== %s  n=%d =====\\n" % (time.strftime("%H:%M:%S"), len(req.messages or [])))
            for _i, _m in enumerate(req.messages or []):
                _role = _m.get("role")
                _txt = flatten_content(_m.get("content"))
                _f.write("[%d] %s: %s\\n" % (_i, _role, _txt[:300].replace("\\n", " | ")))
    except Exception:
        pass'''

if old in src and 'req_dump.log' not in src:
    src = src.replace(old, new, 1)
    with sftp.open('D:/models/hades_service.py', 'w') as f:
        f.write(src.encode('utf-8'))
    sftp.close()
    print('已加调试日志')
else:
    sftp.close()
    print('（已存在或锚点未匹配）')

print('\n=== 语法检查 ===')
print(run('D:\\venvs\\hades-infer\\Scripts\\python.exe -c "import ast;ast.parse(open(r\'D:\\models\\hades_service.py\',encoding=\'utf-8\').read());print(\'OK\')" 2>&1')[:300])

print('\n=== 重启服务 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(4)
run('powershell -NoProfile -Command "Remove-Item D:\\models\\req_dump.log -Force -EA SilentlyContinue"', t=30)
run('schtasks /run /tn HadesSvc 2>&1', t=60)
for i in range(24):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    if '"ok"' in h:
        print('  [%3ds] 就绪' % ((i + 1) * 10))
        break
c.close()
