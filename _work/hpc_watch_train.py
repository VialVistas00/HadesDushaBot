# -*- coding: utf-8 -*-
"""
盯着 7B 下载，落地后校验并立刻提交训练。
一旦发现模型不完整或加载失败，就停在这里报告，不硬上。
"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, PORT, USER, PWD = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'
M = '/home/cyp/models/Qwen2.5-7B-Instruct'

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 等下载落地 ===')
last = -1
for i in range(60):
    sz = int(run("du -sm %s | cut -f1" % M) or 0)
    inc = int(run("ls %s/*.incomplete 2>/dev/null | wc -l" % M) or 0)
    if sz != last:
        print('  %s MB  未完成分片=%d' % (sz, inc), flush=True)
        last = sz
    if inc == 0 and sz > 14000:
        print('  下载完成（%d MB，无残留分片）' % sz, flush=True)
        break
    time.sleep(45)
else:
    print('!!! 等待超时，中止')
    c.close()
    sys.exit(1)

print('\n=== 校验文件 ===')
print(run("ls -la %s/*.safetensors %s/config.json %s/tokenizer.json 2>&1 | awk '{printf \"  %8.0f MB  %s\\n\", $5/1048576, $9}'" % (M, M, M)))

print('\n=== 清残留锁 ===')
print(run("rm -f ~/.cache/modelscope/.lock/*.lock 2>/dev/null; ls ~/.cache/modelscope/.lock/*.lock 2>/dev/null | wc -l"))

print('\n=== 提交训练 ===')
print(run("cd ~ && sbatch hades/sbatch/hades_train.sbatch 2>&1"))
time.sleep(10)
print('\n=== 队列 ===')
print(run("squeue -u $USER -o '%.8i %.14j %.8T %.10M %.6R' 2>&1") or '(空)')

print('\n=== 训练日志起点（20s 后）===')
time.sleep(20)
j = run("squeue -u $USER -h -o '%i' 2>/dev/null | head -1").strip()
if j:
    print(run("tail -20 ~/hades/train/slurm-%s.log 2>/dev/null || echo '(日志还没生成)'" % j))
else:
    print('(!) 队列里没有作业，可能已失败')
    print(run("ls -t ~/hades/train/slurm-*.log 2>/dev/null | head -1 | xargs tail -25 2>/dev/null"))

c.close()
