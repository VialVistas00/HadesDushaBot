# -*- coding: utf-8 -*-
"""验证：挖源码 + 7B 作答是否真的能答对知识题。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=400):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


QS = [
    ('阿里阿德涅的纱线提升多少稀有度', 'RarityBonus'),
    ('关羽形态怎么解锁', 'SpearSpinTravel'),
    ('神圣攻击的加成是多少', '1.40'),
    ('今天天气怎么样', '不知道'),
]

for q, expect in QS:
    body = ('{"messages":[{"role":"user","content":"%s"}],"max_tokens":200,"temperature":0.6}' % q)
    print('\n' + '=' * 60)
    print('Q:', q, '  (期望含:', expect, ')')
    r = run('curl -s --max-time 300 -X POST http://127.0.0.1:8090/v1/chat/completions '
            '-H "Content-Type: application/json" -d "%s" 2>&1'
            % body.replace('"', '\\"'), t=350)
    # 解析并打印
    try:
        import json as J
        d = J.loads(r)
        ans = d['choices'][0]['message']['content']
        u = d.get('usage', {})
        print('A:', ans.replace('\n', ' / ')[:400])
        print('  [证据 %s 字, 挖矿 %ss, 生成 %s tokens]'
              % (u.get('evidence_chars'), u.get('dig_seconds'), u.get('completion_tokens')))
        print('  判定:', '✓' if expect in ans else '✗')
    except Exception as e:
        print('解析失败:', e)
        print(r[:400])
c.close()
