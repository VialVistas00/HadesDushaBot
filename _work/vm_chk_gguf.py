# -*- coding: utf-8 -*-
"""通过虚拟机跳板：查 GGUF 转换进度。"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 队列 ===')
print(run('squeue -u $USER -o "%.8i %.12j %.8T %.10M"'))
print('\n=== 磁盘 ===')
print(run('df -h /home | tail -1'))
print('\n=== 转换日志 ===')
print(run('tail -22 ~/hades/train/gguf-563.log 2>/dev/null')[:1800])
print('\n=== 产物 ===')
print(run('ls -lh ~/hades/gguf/*.gguf 2>/dev/null | awk "{print \\$5, \\$9}"') or '(还没有 gguf)')
print(run('du -sh ~/hades/gguf 2>/dev/null'))
c.close()
