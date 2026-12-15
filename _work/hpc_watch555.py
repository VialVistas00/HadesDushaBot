# -*- coding: utf-8 -*-
"""盯训练：看 loss 是否正常下降、有没有 OOM 或报错。"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect("10.61.190.8", port=9446, username="cyp", password="xxxx8XXXX", timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


for i in range(20):
    st = run("squeue -u $USER -h -o '%T' 2>/dev/null").strip()
    log = run("tail -14 ~/hades/train/slurm-555.log 2>/dev/null")
    err = run("tail -4 ~/hades/train/slurm-555.err 2>/dev/null")
    print('--- %ds  队列=%s ---' % ((i + 1) * 30, st or '已结束'))
    if log:
        for l in log.splitlines()[-8:]:
            print('   ', l[:150])
    if err:
        for l in err.splitlines()[-3:]:
            print('  !', l[:150])
    # 出现 loss 或明确报错就停
    if 'loss' in log or 'Error' in log or 'error' in err.lower() or 'CUDA out of memory' in log + err:
        break
    time.sleep(30)

print('\n=== 完整日志尾部 ===')
print(run("tail -25 ~/hades/train/slurm-555.log 2>/dev/null")[:2000])
print('\n=== stderr ===')
print(run("tail -12 ~/hades/train/slurm-555.err 2>/dev/null")[:1200])
c.close()
