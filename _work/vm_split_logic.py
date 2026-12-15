# -*- coding: utf-8 -*-
"""关掉分条：本地模型模式下长回答只发一条，避免撞 QQ 每分钟 10 条限制。"""
import json, os, sys, time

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


# 1) 先看 planSocialTimeline 怎么拆的、socialV2.send 有哪些参数
sftp = c.open_sftp()
with sftp.open('/C:/qq-bridge/src/bridge.js', 'r') as f:
    src = f.read().decode('utf-8', 'replace')
with sftp.open('/C:/qq-bridge/config.json', 'r') as f:
    cfg = json.loads(f.read().decode('utf-8', 'replace'))
sftp.close()

lines = src.splitlines()
print('=== planSocialTimeline 实现 ===')
for i, l in enumerate(lines, 1):
    if 'function planSocialTimeline' in l:
        for j in range(max(0, i - 2), min(len(lines), i + 40)):
            print('%5d | %s' % (j + 1, lines[j].rstrip()[:130]))
        break

print('\n=== config 里的 socialV2.send ===')
print(json.dumps(cfg.get('socialV2', {}).get('send', {}), ensure_ascii=False, indent=2))
c.close()
