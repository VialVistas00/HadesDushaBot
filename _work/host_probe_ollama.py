# -*- coding: utf-8 -*-
"""通过虚拟机跳板：在宿主 Linux 上探测 Ollama 安装可行性。"""
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 宿主 GPU（和虚拟机共享？）===')
print(run('nvidia-smi --query-gpu=index,name,memory.total,memory.used --format=csv,noheader'))
print(run('nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader') or '(无进程)')

print('\n=== ollama.com 可达性 ===')
print(run('curl -s -o /dev/null -w "%{http_code} %{time_total}s" --max-time 12 https://ollama.com/install.sh'))
print(run('curl -s -o /dev/null -w "%{http_code} %{time_total}s" --max-time 12 https://ollama.com/download/ollama-linux-amd64.tgz'))

print('\n=== 已装 ollama 吗 ===')
print(run('which ollama 2>/dev/null || echo 无'))

print('\n=== 磁盘 ===')
print(run('df -h /home / | tail -2'))
