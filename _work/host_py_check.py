# -*- coding: utf-8 -*-
"""检查宿主 Python 能否做 LoRA 合并（需要 transformers + peft）。"""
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


print('=== python3 ===')
print(run('python3 -V; which python3'))

print('\n=== 关键包 ===')
print(run('python3 -c "import importlib.util as u; '
          '[print(m, \'OK\' if u.find_spec(m) else \'-\') for m in '
          '(\'torch\',\'transformers\',\'peft\',\'safetensors\',\'accelerate\')]" 2>&1'))

print('\n=== 有 venv 吗 ===')
print(run('ls -d ~/.venv* ~/venv* 2>/dev/null || echo 无'))

print('\n=== Ollama 模型存放位置与磁盘 ===')
print(run('du -sh ~/.ollama 2>/dev/null; df -h /home | tail -1'))
print(run('ls ~/.ollama/models/blobs 2>/dev/null | head -3'))

print('\n=== / (根分区) 空间更宽松吗 ===')
print(run('df -h / | tail -1'))

print('\n=== ollama 是否支持从 safetensors 导入 ===')
print(run('ollama create --help 2>&1 | head -12'))
