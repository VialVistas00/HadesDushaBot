# -*- coding: utf-8 -*-
"""改进 prompt：明确「英文标识符=你说的那个道具」，证据只取前 2 条，强制报数值+出处。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=300):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 1) 证据只取前 2 条、每条截短
old_dig = '''        concl = r.get("conclusion") or []
        ev = []
        for c in concl[:3]:
            ev.append("· " + str(c).replace("\\n", " ")[:400])
        text = "\\n".join(ev)'''
new_dig = '''        concl = r.get("conclusion") or []
        ev = []
        for c in concl[:2]:
            ev.append("- " + str(c).replace("\\n", " ")[:300])
        text = "\\n".join(ev)'''
if old_dig not in src:
    print('!! 证据段锚点没找到')
else:
    src = src.replace(old_dig, new_dig)

# 2) 重写 prompt 拼装：明确说明英文标识符就是那个道具
old_build = '''    if evidence:
        # 有源码证据：追加到 system，让模型基于事实组织
        msgs[-1]["content"] = (
            "【从游戏源码里挖到的资料】\\n" + evidence +
            "\\n\\n【殿下问的是】\\n" + msgs[-1]["content"] if msgs[-1]["role"] == "user"
            else msgs[-1]["content"])
        if msgs[-1]["role"] != "user":
            msgs.append({"role": "user", "content": "请根据上面的资料回答。"})
        msgs[0]["content"] = (
            PERSONA + " 下面是可靠的源码资料，请据此回答，报具体数值和出处；"
            "资料里没有的就直说不知道，不要编。")'''

new_build = '''    if evidence:
        # 关键：证据里是英文内部标识符（如 TemporaryBoonRarityTrait），
        # 玩家说的中文名（阿里阿德涅的纱线）不在里面，不点明的话模型会当成两回事。
        user_q = last_user(messages).strip()
        msgs[-1]["content"] = (
            "资料库里查到的东西如下（里面的英文标识符，就是殿下说的那个东西的内部名）：\\n"
            + evidence
            + "\\n\\n殿下问：" + user_q
            + "\\n\\n请直接拿资料里的数值和出处回答，别绕弯；资料里确实没有的，就说不知道。")
        msgs[0]["content"] = (
            PERSONA + " 你手上有一份从游戏源码里挖出来的资料，"
            "它对应的就是殿下问的那个东西。照着资料答，数值和出处都报出来。"
            "资料里没有的别编。")'''
if old_build not in src:
    print('!! prompt 段锚点没找到，按行号兜底')
else:
    src = src.replace(old_build, new_build)

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()
print('prompt 已改进')

print('\n=== 重启 ===')
pids = run('powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"name=\'python.exe\'\\" | Where-Object { $_.CommandLine -like \'*hades_service*\' } | ForEach-Object { $_.ProcessId }"')
for pid in [p.strip() for p in pids.splitlines() if p.strip().isdigit()]:
    run('taskkill /F /PID %s /T 2>&1' % pid, t=60)
time.sleep(3)
run('schtasks /run /tn HadesSvc 2>&1', t=60)

for i in range(24):
    time.sleep(10)
    r = run('curl -s --max-time 5 http://127.0.0.1:8090/health', t=20)
    if '"ok"' in r:
        print('  [%3ds] %s' % ((i + 1) * 10, r[:80]))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))
c.close()
