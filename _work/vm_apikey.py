# -*- coding: utf-8 -*-
"""给 local-hades 配一个占位 API key，重启 DSH 生效。"""
import os, sys, time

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


P = '/C:/Users/HPCT/.dsh/profiles/web/cordis.patch.yml'
sftp = c.open_sftp()
with sftp.open(P, 'r') as f:
    content = f.read().decode('utf-8', 'replace')

if 'LOCAL_HADES_API_KEY' in content:
    print('已配置过 apiKeyEnv')
else:
    old = '''      local-hades:
        displayName: 本地杜莎（微调 7B）
        api: openai-completions'''
    new = '''      local-hades:
        displayName: 本地杜莎（微调 7B）
        apiKeyEnv: LOCAL_HADES_API_KEY
        api: openai-completions'''
    if old not in content:
        print('!! 找不到锚点，打印当前 local-hades 段：')
        idx = content.find('local-hades')
        print(content[max(0, idx - 50):idx + 300])
        sftp.close()
        sys.exit(1)
    content = content.replace(old, new)
    STAMP = time.strftime('%Y%m%d-%H%M%S')
    with sftp.open(P + '.bak3-' + STAMP, 'w') as f:
        f.write(content.encode('utf-8'))
    with sftp.open(P, 'w') as f:
        f.write(content.encode('utf-8'))
    print('已加 apiKeyEnv（备份 bak3-%s）' % STAMP)

sftp.close()

print('\n=== 确认 ===')
print(run('powershell -NoProfile -Command "Select-String -Path C:\\Users\\HPCT\\.dsh\\profiles\\web\\cordis.patch.yml -Pattern \'local-hades\' -Context 0,5 | Select-Object -First 1 | ForEach-Object { $_.Line; $_.Context.PostContext }"')[:500])

print('\n=== 设置环境变量 ===')
print('  ', run('setx LOCAL_HADES_API_KEY "sk-local-hades" /M 2>&1', t=60))
print('  ', run('setx LOCAL_HADES_API_KEY "sk-local-hades" 2>&1', t=60))

print('\n=== 重启 DSH ===')
print('  ', run('taskkill /F /IM "DeepSeek Harness.exe" /T 2>&1', t=90)[:200])
time.sleep(4)
run('schtasks /run /tn HadesDshRestart 2>&1', t=60)

for i in range(12):
    time.sleep(10)
    port = run('netstat -ano | findstr "127.0.0.1:3080" | findstr LISTENING')
    if port:
        print('  [%3ds] 3080 已起' % ((i + 1) * 10))
        break
else:
    print('  !! DSH 没起来')
    print(run('powershell -NoProfile -Command "Get-Content C:\\qq-bridge\\logs\\dshweb.out -Tail 15"')[:1200])
c.close()
