# -*- coding: utf-8 -*-
"""前台跑推理服务，抓启动失败的真实错误。"""
import os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 语法检查 ===')
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe -c "import ast; ast.parse(open(r\'D:\\models\\hades_service.py\',encoding=\'utf-8\').read()); print(\'syntax OK\')" 2>&1')[:800])

print('\n=== 前台跑 25 秒，抓输出 ===')
print(run('C:\\Users\\HPCT\\tools\\python\\python.exe D:\\models\\hades_service.py 2>&1', t=30)[:2500])
c.close()
