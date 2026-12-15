# -*- coding: utf-8 -*-
"""上传训练数据与脚本到超算。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

HOST, PORT, USER, PWD = '10.61.190.8', 9446, 'cyp', 'xxxx8XXXX'
KB = r'D:\数据文件\项目\Hades杜莎bot\hades-kb'

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, port=PORT, username=USER, password=PWD, timeout=20,
          allow_agent=False, look_for_keys=False)


def run(cmd, t=40):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


run('mkdir -p ~/hades-train/out')
sftp = c.open_sftp()
files = [
    (os.path.join(KB, 'train', 'train_clean.jsonl'), '/home/cyp/hades-train/train_clean.jsonl'),
    (r'D:\数据文件\项目\Hades杜莎bot\_work\persona.txt', '/home/cyp/hades-train/persona.txt'),
    (r'D:\数据文件\项目\Hades杜莎bot\_work\train_qlora.py', '/home/cyp/hades-train/train_qlora.py'),
]
for src, dst in files:
    if not os.path.exists(src):
        print('缺文件:', src)
        continue
    sftp.put(src, dst)
    print('上传 %-22s %6.1f KB' % (os.path.basename(src), os.path.getsize(src) / 1024))
sftp.close()

print('\n--- 远端确认 ---')
print(run('ls -la ~/hades-train/ ; wc -l ~/hades-train/train_clean.jsonl ~/hades-train/persona.txt'))
c.close()
