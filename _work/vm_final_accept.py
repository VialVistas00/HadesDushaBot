# -*- coding: utf-8 -*-
"""回滚证据长度保质量，确认最终状态。"""
import os, sys, time, json

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=600):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 证据恢复到 220 字（150 会丢关键字段）
src = src.replace('ev.append("- " + s[:150])', 'ev.append("- " + s[:240])')
# 输入上限回到 1500
src = src.replace('> 1200:', '> 1500:')
src = src.replace('[0, -1200:]', '[0, -1500:]')
src = src.replace('[:, -1200:]', '[:, -1500:]')

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()
print('证据长度恢复 240 字，输入上限 1500')

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(4)
run('schtasks /run /tn HadesSvc 2>&1', t=60)
for i in range(24):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    if '"ok"' in h:
        print('  [%3ds] 就绪' % ((i + 1) * 10))
        break

print('\n=== 最终验收 6 条 ===')
QS = [('神圣攻击的加成是多少', '1.40'),
      ('阿里阿德涅的纱线提升多少稀有度', 'RareBonus'),
      ('极速砍杀的持续时间', '0.12'),
      ('心动打击提升多少', '1.8'),
      ('关羽形态怎么解锁', '阿喀琉斯'),
      ('今天天气怎么样', '不知道')]
ok = 0
for i, (q, must) in enumerate(QS, 1):
    body = json.dumps({"messages": [{"role": "user", "content": q}],
                       "max_tokens": 150, "temperature": 0.6}, ensure_ascii=False)
    t0 = time.time()
    r = run('curl -s --max-time 200 -X POST http://127.0.0.1:8090/v1/chat/completions '
            '-H "Content-Type: application/json" -d "%s" 2>&1' % body.replace('"', '\\"'), t=250)
    dt = time.time() - t0
    try:
        d = json.loads(r)
        ans = d['choices'][0]['message']['content']
        u = d.get('usage', {})
        good = must in ans
        ok += 1 if good else 0
        print('  [%d] %4.1fs dig=%4ss %s | %s'
              % (i, dt, u.get('dig_seconds'), '✓' if good else '✗', ans.replace('\n', ' ')[:95]))
    except Exception as e:
        print('  [%d] %4.1fs 失败 %s' % (i, dt, r[:100]))
print('\n命中 %d/%d' % (ok, len(QS)))
c.close()
