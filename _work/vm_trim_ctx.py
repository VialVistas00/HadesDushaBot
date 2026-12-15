# -*- coding: utf-8 -*-
"""修推理服务：只取最近几轮对话，别把整个历史塞进去。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=180):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


# 读现有脚本，替换 normalize 和截断逻辑
sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

OLD_NORM = '''    if not out:
        out = [{"role": "user", "content": "你好"}]
    if out[0]["role"] == "assistant":
        out.insert(0, {"role": "user", "content": "你好"})
    return out'''

NEW_NORM = '''    if not out:
        out = [{"role": "user", "content": "你好"}]
    if out[0]["role"] == "assistant":
        out.insert(0, {"role": "user", "content": "你好"})
    # DSH 会把整个会话历史全发过来（实测 16 万 token），本地 7B 吃不下也跑不动。
    # 只留 system + 最近 4 条，够回答当前这句就行。
    sys_msgs = [m for m in out if m["role"] == "system"][:1]
    rest = [m for m in out if m["role"] != "system"][-4:]
    out = sys_msgs + rest
    # 单条消息也别太长（工具返回可能是几万字）
    for m in out:
        if len(m["content"]) > 2000:
            m["content"] = m["content"][:2000] + "…"
    return out'''

if OLD_NORM not in src:
    print('!! 找不到 normalize 的锚点')
    sftp.close()
    sys.exit(1)

src = src.replace(OLD_NORM, NEW_NORM)

OLD_TRUNC = '''        # 长上下文会拖慢 CPU 推理，超过 3000 token 就从前面截
        if ids["input_ids"].shape[1] > 3000:
            ids["input_ids"] = ids["input_ids"][:, -3000:]
            ids["attention_mask"] = ids["attention_mask"][:, -3000:]'''

NEW_TRUNC = '''        # 兜底截断：超过 1500 token 只留尾部
        if ids["input_ids"].shape[1] > 1500:
            ids["input_ids"] = ids["input_ids"][:, -1500:]
            ids["attention_mask"] = ids["attention_mask"][:, -1500:]'''

if OLD_TRUNC in src:
    src = src.replace(OLD_TRUNC, NEW_TRUNC)
else:
    print('  (截断段没找到，跳过)')

sftp2 = c.open_sftp()
with sftp2.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp2.close()
sftp.close()
print('服务脚本已修（只取最近 4 条 + 1500 token 上限）')

print('\n=== 重启服务 ===')
pids = run('powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' }).ProcessId"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    print('  kill', pid, run('taskkill /F /PID %s /T 2>&1' % pid, t=60)[:40])
time.sleep(3)
run('schtasks /run /tn HadesSvc 2>&1', t=60)
for i in range(15):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    print('  [%3ds] %s' % ((i + 1) * 10, r[:60] or '(还没起)'))
    if '"ok"' in r:
        break
c.close()
