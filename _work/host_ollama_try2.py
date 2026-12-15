# -*- coding: utf-8 -*-
"""试相对路径 / 单文件 / 检查 Ollama 对 safetensors 的要求。"""
import base64, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 合并目录内容确认 ===')
print(run('ls /tmp/hades-merged/'))

print('\n=== 方案A：相对路径 ===')
mf_a = '''FROM ./hades-merged

PARAMETER temperature 0.7
PARAMETER num_ctx 4096
'''
b64 = base64.b64encode(mf_a.encode()).decode()
run("echo '%s' | base64 -d > /tmp/ModelfileA" % b64, t=30)
print(run('cd /tmp && ollama create hades-a -f ModelfileA 2>&1 | tail -8', t=420))

print('\n=== 方案B：直接指向第一个分片 ===')
mf_b = '''FROM ./hades-merged/model-00001-of-00004.safetensors

PARAMETER temperature 0.7
'''
b64 = base64.b64encode(mf_b.encode()).decode()
run("echo '%s' | base64 -d > /tmp/ModelfileB" % b64, t=30)
print(run('cd /tmp && ollama create hades-b -f ModelfileB 2>&1 | tail -8', t=420))

print('\n=== 当前模型列表 ===')
print(run('ollama list'))
c.close()
