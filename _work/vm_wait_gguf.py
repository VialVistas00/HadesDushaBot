# -*- coding: utf-8 -*-
"""通过虚拟机跳板：轮询 GGUF 转换进度，完成后自动同步到虚拟机。"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

H = paramiko.SSHClient()
H.set_missing_host_key_policy(paramiko.AutoAddPolicy())
H.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def hrun(cmd, t=180):
    _, o, e = H.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


for i in range(40):
    time.sleep(45)
    q = hrun('squeue -u $USER -h -o "%j %T" 2>/dev/null')
    log = hrun('tail -6 ~/hades/train/gguf-563.log 2>/dev/null')
    gg = hrun('ls -lh ~/hades/gguf/*.gguf 2>/dev/null | awk "{print \\$5, \\$9}"')
    df = hrun('df -h /home | tail -1')
    last = [l for l in log.splitlines() if l.strip()][-1][:100] if log.strip() else ''
    print('[%2dm] %s | %s' % ((i + 1) * 45 // 60, last, df.split()[3] if df else ''))
    if gg:
        for line in gg.splitlines():
            print('      ' + line)
    if 'hades-gguf' not in q:
        print('\n=== 转换结束，最终日志 ===')
        print(log)
        print('\n=== 产物 ===')
        print(gg or '(无 gguf)')
        break

H.close()
