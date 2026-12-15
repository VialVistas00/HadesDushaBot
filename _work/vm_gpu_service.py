# -*- coding: utf-8 -*-
"""补全 venv 依赖，把服务改成 GPU 加载，重启并测速。"""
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


PY = r'D:\venvs\hades-infer\Scripts\python.exe'

print('=== venv 现有包 ===')
print(run('"%s" -m pip list 2>&1 | findstr /i "torch transformers peft accelerate fastapi uvicorn sentencepiece"' % PY, t=120))

print('\n=== 补装缺失的（浙大镜像）===')
print(run('"%s" -m pip install -q transformers peft accelerate fastapi uvicorn '
          'sentencepiece protobuf -i https://mirrors.zju.edu.cn/pypi/web/simple 2>&1' % PY, t=900)[-500:])

print('\n=== 版本确认 ===')
print(run('"%s" -c "import torch,transformers,peft,fastapi;'
          'print(\'torch\',torch.__version__,\'cuda\',torch.cuda.is_available());'
          'print(\'tf\',transformers.__version__,\'peft\',peft.__version__)" 2>&1' % PY, t=300)[:600])

# 改服务：GPU 加载
print('\n=== 改服务为 GPU 加载 ===')
sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

src = src.replace(
    'model = AutoModelForCausalLM.from_pretrained(\n    BASE, torch_dtype=torch.bfloat16, device_map="cpu",\n    trust_remote_code=True, low_cpu_mem_usage=True)',
    'DEVICE = "cuda" if torch.cuda.is_available() else "cpu"\n'
    'print("device:", DEVICE, flush=True)\n'
    'model = AutoModelForCausalLM.from_pretrained(\n'
    '    BASE, torch_dtype=torch.bfloat16 if DEVICE == "cuda" else torch.bfloat16,\n'
    '    device_map={"": 0} if DEVICE == "cuda" else "cpu",\n'
    '    trust_remote_code=True, low_cpu_mem_usage=True)')

# GPU 下不需要 64 线程
src = src.replace('torch.set_num_threads(64)',
                  'if DEVICE == "cpu":\n    torch.set_num_threads(64)')

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()
print('已改为 GPU 优先')

# 启动脚本改用 venv python
BAT = r'''@echo off
chcp 65001 >nul 2>&1
cd /d D:\models
D:\venvs\hades-infer\Scripts\python.exe hades_service.py > D:\models\service.log 2>&1
'''
sftp = c.open_sftp()
with sftp.open('C:/Users/HPCT/start_hades_svc.bat', 'w') as f:
    f.write(BAT.encode('utf-8'))
sftp.close()
print('启动脚本已切到 venv')

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /delete /tn HadesSvc /f 2>nul', t=60)
run('schtasks /create /tn HadesSvc /tr "C:\\Users\\HPCT\\start_hades_svc.bat" /sc once /st 23:51 /f', t=60)
run('schtasks /run /tn HadesSvc 2>&1', t=60)

print('\n=== 等就绪 ===')
for i in range(24):
    time.sleep(10)
    h = run('curl -s --max-time 4 http://127.0.0.1:8090/health', t=15)
    if '"ok"' in h:
        print('  [%3ds] %s' % ((i + 1) * 10, h[:70]))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))

print('\n=== 显存占用 ===')
print(run('nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'))
c.close()
