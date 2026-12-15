# -*- coding: utf-8 -*-
"""修 direct 作用域问题：在普通聊天路径里重新计算，不用块内变量。"""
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


P = '/C:/qq-bridge/src/bridge.js'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    src = f.read().decode('utf-8', 'replace')

old = '''    if (direct) {
      const localAnswer = await askLocalHades(plainContent);'''
new = '''    // 注意：direct 是在上面 social 分支的块作用域里定义的，这里拿不到，必须重算。
    const directHere = isDirectAddress(plainContent, event, kind) || quoteTargetIsSelf;
    if (directHere) {
      const localAnswer = await askLocalHades(plainContent);'''

if old not in src:
    print('!! 锚点没找到')
    sftp.close()
    sys.exit(1)
src = src.replace(old, new, 1)
print('已改为重算 directHere')

with sftp.open(P, 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()

print('\n=== 语法检查 ===')
r = run('"C:\\Program Files\\nodejs\\node.exe" --check C:\\qq-bridge\\src\\bridge.js 2>&1')
print(r[:400] or '(通过)')

print('\n=== 确认改动位置 ===')
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    s2 = f.read().decode('utf-8', 'replace')
sftp.close()
for i, l in enumerate(s2.splitlines(), 1):
    if 'directHere' in l or 'askLocalHades(plainContent)' in l:
        print('%5d | %s' % (i, l.strip()[:110]))

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'node.exe\'\\" | Where-Object { $_.CommandLine -like \'*src\\bridge.js*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesBridgeStart 2>&1', t=60)
time.sleep(22)
print(run('netstat -ano | findstr LISTENING | findstr ":3100"') or '(未起)')

print('\n=== 直接用假消息测前置路由（不过 QQ，只验证函数能跑）===')
print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\bridge.out -Tail 5"')[:600])
c.close()
