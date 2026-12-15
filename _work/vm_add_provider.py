# -*- coding: utf-8 -*-
"""在 DSH 配置里加一个 local provider（指向本地 8090），不动默认模型。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)

P = '/C:/Users/HPCT/.dsh/profiles/web/cordis.patch.yml'
sftp = c.open_sftp()

with sftp.open(P, 'r') as f:
    content = f.read().decode('utf-8', 'replace')

# 幂等：已存在就不重复加
if 'local-hades' in content:
    print('local provider 已存在，跳过')
    sftp.close()
    sys.exit(0)

lines = content.splitlines(True)

# 找 "      intern:" 这一行（providers 下的第一个 provider，6 空格缩进）
target_idx = None
for i, l in enumerate(lines):
    if l.rstrip() == '      intern:':
        target_idx = i
        break

if target_idx is None:
    print('!! 没找到 intern: 锚点，放弃')
    sftp.close()
    sys.exit(1)

print('锚点行号: %d' % (target_idx + 1))

BLOCK = '''      local-hades:
        displayName: 本地杜莎（微调 7B）
        api: openai-completions
        baseURL: http://127.0.0.1:8090/v1
        models:
          - id: hades-dusa
            name: hades-dusa
'''

lines.insert(target_idx, BLOCK)
new_content = ''.join(lines)

# 备份（时间戳）
STAMP = time.strftime('%Y%m%d-%H%M%S')
with sftp.open(P + '.bak2-' + STAMP, 'w') as f:
    f.write(content.encode('utf-8'))
print('备份: cordis.patch.yml.bak2-%s' % STAMP)

with sftp.open(P, 'w') as f:
    f.write(new_content.encode('utf-8'))
sftp.close()
print('已写入，新增 %d 字节' % (len(new_content) - len(content)))

# 打印新段落供核对
for i, l in enumerate(new_content.splitlines()[target_idx - 2:target_idx + 14], target_idx - 1):
    print('%4d | %s' % (i, l))
c.close()
