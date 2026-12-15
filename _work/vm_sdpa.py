# -*- coding: utf-8 -*-
"""启用 SDPA 注意力 + 检查生成参数，把 GPU 吞吐拉起来。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=900):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 1) 加 attn_implementation="sdpa"
old = '''    device_map={"": 0} if DEVICE == "cuda" else "cpu",
    trust_remote_code=True, low_cpu_mem_usage=True)'''
new = '''    device_map={"": 0} if DEVICE == "cuda" else "cpu",
    trust_remote_code=True, low_cpu_mem_usage=True,
    attn_implementation="sdpa" if DEVICE == "cuda" else "eager")'''
if old in src:
    src = src.replace(old, new)
    print('已启用 SDPA')
else:
    print('  (锚点没匹配，打印当前加载段)')
    i = src.find('AutoModelForCausalLM.from_pretrained')
    print(src[i - 100:i + 400])

# 2) 显式开 use_cache + 只在 GPU 上 bf16
src = src.replace('pad_token_id=tok.eos_token_id)',
                  'pad_token_id=tok.eos_token_id, use_cache=True)')

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()

print('\n=== 语法检查 ===')
print(run('D:\\venvs\\hades-infer\\Scripts\\python.exe -c "import ast;ast.parse(open(r\'D:\\models\\hades_service.py\',encoding=\'utf-8\').read());print(\'OK\')" 2>&1')[:300])

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(4)
run('schtasks /run /tn HadesSvc 2>&1', t=60)

print('=== 等就绪 ===')
for i in range(24):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    if '"ok"' in h:
        print('  [%3ds] 就绪' % ((i + 1) * 10))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))

print('\n=== 单条压测（看 tok/s）===')
body = '{"messages":[{"role":"user","content":"神圣攻击的加成是多少"}],"max_tokens":120,"temperature":0.6}'
r = run('curl -s --max-time 200 -X POST http://127.0.0.1:8090/v1/chat/completions '
        '-H "Content-Type: application/json" -d "%s" 2>&1' % body.replace('"', '\\"'), t=250)
print(r[:500])

print('\n=== 服务日志里看到的耗时 ===')
time.sleep(2)
print(run('powershell -NoProfile -Command "Get-Content D:\\models\\service.log | Select-String -Pattern \'\\[req\\]\' | Select-Object -Last 2"'))
print(run('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'))
c.close()
