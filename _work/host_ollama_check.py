# -*- coding: utf-8 -*-
"""通过虚拟机跳板：在宿主用 Ollama 导入「base + LoRA」。
Ollama 自带 GGUF 转换，绕开 convert 脚本的版本地狱。
"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== ollama 版本 ===')
print(run('ollama --version 2>&1 | head -3'))
print('\n=== 服务状态 ===')
print(run('curl -s --max-time 5 http://127.0.0.1:11434/api/version 2>&1') or '(未运行)')
print('\n=== 已有哪些模型 ===')
print(run('ollama list 2>&1 | head -6'))

print('\n=== 磁盘 ===')
print(run('df -h /home | tail -1'))

print('\n=== 模型与 adapter ===')
print(run('ls -d ~/models/Qwen2.5-7B-Instruct ~/hades/train/out/hades-lora-v3 2>/dev/null'))
print(run('du -sh ~/models/Qwen2.5-7B-Instruct ~/hades/train/out/hades-lora-v3 2>/dev/null'))
