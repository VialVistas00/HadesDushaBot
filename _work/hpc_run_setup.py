# -*- coding: utf-8 -*-
"""上传文件 + 后台跑安装 + 轮询进度。"""
import sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, PORT, USER, PWD = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=60):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


sftp = c.open_sftp()
sftp.put(r'D:\数据文件\项目\Hades杜莎bot\_work\hpc_setup.sh', '/home/cyp/hades_setup.sh')
sftp.chmod('/home/cyp/hades_setup.sh', 0o755)
sftp.close()
print('脚本已上传')

# 用 setsid + nohup 后台跑，SSH 断开也不影响
run("cd ~ && rm -f hades_setup.log && "
    "setsid nohup bash hades_setup.sh > /dev/null 2>&1 < /dev/null & echo started", t=20)
time.sleep(3)
print('已启动，等待中…\n')

for i in range(40):
    time.sleep(20)
    log = run("tail -6 ~/hades_setup.log 2>/dev/null || echo '(无日志)'", t=20)
    print('--- %ds ---' % ((i + 1) * 20))
    for l in log.splitlines()[-4:]:
        print('   ', l[:150])
    if 'READY' in log or 'FAILED' in log:
        break

print('\n=== 完整日志尾部 ===')
print(run("tail -30 ~/hades_setup.log", t=30)[:2500])
c.close()
