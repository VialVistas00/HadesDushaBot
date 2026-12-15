# -*- coding: utf-8 -*-
"""给证据补上中文名：用 name_index 把 identifier 反查成玩家认识的名字。"""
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


print('=== 确认 name_index.json 在虚拟机上 ===')
print(run('dir D:\\hades-kb\\index\\name_index.json 2>nul'))

sftp = c.open_sftp()
with sftp.open('D:/models/hades_service.py', 'r') as f:
    src = f.read().decode('utf-8', 'replace')

# 1) 加载 name_index（identifier -> 中文名）
old_load = '''# ── 加载挖矿工具（纯本地函数，不起 HTTP）──
mine = None'''
new_load = '''# ── identifier -> 中文名 反查表（模型只认中文名，不认英文标识符）──
ZH = {}
try:
    with open(r"D:\\hades-kb\\index\\name_index.json", "r", encoding="utf-8") as _f:
        _idx = json.load(_f)
    for _g, _bucket in _idx.items():
        for _cn, _ids in _bucket.items():
            for _id in _ids:
                ZH.setdefault(_id, _cn)
    print("中文名映射 %d 条" % len(ZH), flush=True)
except Exception as _e:
    print("name_index 加载失败:", _e, flush=True)


def zh_name(ident):
    return ZH.get(ident, "")


# ── 加载挖矿工具（纯本地函数，不起 HTTP）──
mine = None'''
if old_load not in src:
    print('!! 加载段锚点没找到')
else:
    src = src.replace(old_load, new_load)

# 2) 证据生成时把中文名插进去
old_dig = '''        concl = r.get("conclusion") or []
        ev = []
        for c in concl[:2]:
            ev.append("- " + str(c).replace("\\n", " ")[:300])
        text = "\\n".join(ev)'''
new_dig = '''        concl = r.get("conclusion") or []
        ev = []
        for line in concl[:3]:
            s = str(line).replace("\\n", " ")
            # 形如 "TemporaryBoonRarityTrait（TraitData.lua:20083）：RarityBonus=..."
            # 把开头那个英文标识符换成「中文名（标识符）」
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\\s*(（|\\()", s)
            if m:
                ident = m.group(1)
                cn = zh_name(ident)
                if cn:
                    s = cn + "（" + ident + "）" + s[m.end(1):]
            ev.append("- " + s[:320])
        text = "\\n".join(ev)'''
if old_dig not in src:
    print('!! 证据段锚点没找到')
else:
    src = src.replace(old_dig, new_dig)

# 3) 确保有 re 模块
if '\nimport re\n' not in src and 'import re' not in src.split('\n\n')[0]:
    src = src.replace('import json, os, sys, time',
                      'import json, os, re, sys, time', 1)
    print('  已补 import re')

with sftp.open('D:/models/hades_service.py', 'w') as f:
    f.write(src.encode('utf-8'))
sftp.close()
print('服务已更新（证据带中文名）')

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
        print('  [%3ds] %s' % ((i + 1) * 10, r[:90]))
        break
    if i % 3 == 0:
        print('  [%3ds] 加载中…' % ((i + 1) * 10))
c.close()
