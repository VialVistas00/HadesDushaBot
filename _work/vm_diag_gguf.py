# -*- coding: utf-8 -*-
"""查 GGUF 转换失败的完整原因。"""
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 完整日志 ===')
print(run('cat ~/hades/train/gguf-563.log 2>/dev/null')[-3000:])

print('\n=== stderr ===')
print(run('tail -20 ~/hades/train/gguf-563.err 2>/dev/null')[-1500:] or '(空)')

print('\n=== gguf 目录 ===')
print(run('ls -lh ~/hades/gguf/ 2>/dev/null'))

print('\n=== llama.cpp 是否 clone 成功 ===')
print(run('ls ~/hades/gguf/llama.cpp 2>/dev/null | head -8') or '(没有)')

print('\n=== build 目录 ===')
print(run('ls ~/hades/gguf/llama.cpp/build/bin 2>/dev/null | head -8') or '(没有 build/bin)')
