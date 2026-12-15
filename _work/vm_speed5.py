# -*- coding: utf-8 -*-
"""连续测 5 条，看稳态速度（第一条含预热）。"""
import os, sys, time, json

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


QS = [
    '神圣攻击的加成是多少',
    '阿里阿德涅的纱线提升多少稀有度',
    '极速砍杀的持续时间',
    '心动打击提升多少',
    '今天天气怎么样',
]

print('=== 连续 5 条（第一条通常含预热）===')
for i, q in enumerate(QS, 1):
    body = json.dumps({"messages": [{"role": "user", "content": q}],
                       "max_tokens": 120, "temperature": 0.6}, ensure_ascii=False)
    t0 = time.time()
    r = run('curl -s --max-time 200 -X POST http://127.0.0.1:8090/v1/chat/completions '
            '-H "Content-Type: application/json" -d "%s" 2>&1' % body.replace('"', '\\"'), t=250)
    dt = time.time() - t0
    try:
        d = json.loads(r)
        ans = d['choices'][0]['message']['content']
        u = d.get('usage', {})
        n = u.get('completion_tokens', 0)
        print('  [%d] %.1fs  %d tok  dig=%ss  %.1f tok/s | %s'
              % (i, dt, n, u.get('dig_seconds'), n / max(0.1, dt - (u.get('dig_seconds') or 0)),
                 ans.replace('\n', ' ')[:90]))
    except Exception as e:
        print('  [%d] %.1fs 解析失败: %s' % (i, dt, r[:150]))

print('\n=== 服务日志 ===')
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\' | Select-Object -Last 6"'))
c.close()
