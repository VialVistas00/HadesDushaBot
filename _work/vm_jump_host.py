# -*- coding: utf-8 -*-
"""在虚拟机上跑：通过 paramiko 连回宿主 Linux（超算），执行命令。
本机 -> 超算 的链路断了，但虚拟机 -> 宿主 是通的。
"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

TARGETS = [
    ('192.168.122.1', 9446),
    ('192.168.122.1', 22),
    ('10.61.190.8', 9446),
]


def try_connect(host, port):
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(host, port=port, username='cyp', password='REDACTED_PLACEHOLDER',
              timeout=20, allow_agent=False, look_for_keys=False)
    return c


c = None
for host, port in TARGETS:
    try:
        print('试 %s:%d ...' % (host, port), end=' ')
        c = try_connect(host, port)
        print('成功')
        break
    except Exception as e:
        print('失败 (%s)' % type(e).__name__)

if not c:
    print('全部失败')
    sys.exit(1)


def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('\n=== 宿主状态 ===')
print(run('hostname; df -h /home | tail -1'))
print('\n=== 队列 ===')
print(run('squeue -u $USER -o "%.8i %.12j %.8T %.10M"') or '(空)')
print('\n=== 8899 HTTP 服务还在吗 ===')
print(run('ss -tlnp 2>/dev/null | grep 8899 || echo "未监听"'))
print('\n=== GGUF 目录 ===')
print(run('ls -lh ~/hades/gguf/ 2>/dev/null | tail -5 || echo "(无)"'))

print('\n=== 如果 HTTP 停了，重启它 ===')
if '未监听' in run('ss -tlnp 2>/dev/null | grep 8899 || echo "未监听"'):
    print(run('cd ~ && sbatch hades/sbatch/hades_http.sbatch 2>&1'))
    time.sleep(8)
    print(run('curl -s -o /dev/null -w "%{http_code}" --max-time 8 http://192.168.122.1:8899/Qwen2.5-7B-Instruct/config.json'))

c.close()
