# -*- coding: utf-8 -*-
"""下载已完成，立刻校验并提交训练。"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, PORT, USER, PWD = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'
M = '/home/cyp/models/Qwen2.5-7B-Instruct'

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=90):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 1. 文件清单 ===')
print(run("cd " + M + " && ls -la | tail -14"))

print('\n=== 2. 必需文件是否齐全 ===')
need = ['config.json', 'tokenizer.json', 'tokenizer_config.json',
        'model-00001-of-00004.safetensors', 'model-00002-of-00004.safetensors',
        'model-00003-of-00004.safetensors', 'model-00004-of-00004.safetensors']
missing = []
for f in need:
    r = run("test -f " + M + "/" + f + " && echo OK || echo MISSING")
    if 'MISSING' in r:
        missing.append(f)
    print('  ' + f.ljust(38) + ('OK' if 'OK' in r else '缺失'))
if missing:
    print('\n!!! 缺文件，不能启动训练')
    c.close()
    sys.exit(1)

print('\n=== 3. 清残留锁 ===')
run("rm -f ~/.cache/modelscope/.lock/*.lock 2>/dev/null")
print('  已清')

print('\n=== 4. 提交训练 ===')
out = run("cd ~ && sbatch hades/sbatch/hades_train.sbatch 2>&1")
print('  ' + out)
time.sleep(12)
print('\n=== 5. 队列 ===')
print(run("squeue -u $USER -o '%.8i %.14j %.8T %.10M %.6R'") or '(空)')
c.close()
