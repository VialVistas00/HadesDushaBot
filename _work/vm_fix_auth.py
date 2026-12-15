# -*- coding: utf-8 -*-
"""
把 config.json 的 dsh.authToken 清空，让 bridge 走自动鉴权：
  · 优先用本机签名密钥铸造浏览器会话 Cookie（不怕 DSH 重启换 token）
  · 兜底从 ~/.dsh/logs/server-*.log 发现 launch token
然后重启 bridge 并观察日志。
"""
import json, os, re, shutil, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def sh(cmd, t=90):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd],
                       capture_output=True, text=True, timeout=t,
                       encoding='utf-8', errors='replace')
    return ((r.stdout or '') + (r.stderr or '')).strip()


print('=== DSH 自己的日志目录 ===')
home = os.path.expanduser(r'~\.dsh')
for d in (os.path.join(home, 'logs'), os.path.join(home, 'guard', 'logs')):
    print(' ', d, '->', sorted(os.listdir(d))[:6] if os.path.isdir(d) else 'MISSING')

CFG = r'C:\qq-bridge\config.json'
cfg = json.load(open(CFG, encoding='utf-8'))
print('\n当前 dsh.authToken =', repr(cfg['dsh'].get('authToken')))

if cfg['dsh'].get('authToken'):
    bak = CFG + '.bak-cleartoken-' + time.strftime('%Y%m%d-%H%M%S')
    shutil.copy2(CFG, bak)
    print('备份 ->', os.path.basename(bak))
    cfg['dsh']['authToken'] = ''
    with open(CFG, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    back = json.load(open(CFG, encoding='utf-8'))
    assert back['dsh']['authToken'] == ''
    print('已清空并通过回读校验')

print('\n=== 重启 bridge ===')
print(sh("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | "
         "Where-Object { $_.CommandLine -like '*bridge.js*' } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; 'killed ' + $_.ProcessId }"))
time.sleep(4)
print(sh('schtasks /end /tn HadesBridge 2>&1 | Out-Null; schtasks /run /tn HadesBridge 2>&1'))
time.sleep(22)

print('\n=== bridge 进程 ===')
print(sh("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | "
         "Where-Object { $_.CommandLine -like '*bridge.js*' } | "
         "ForEach-Object { 'pid=' + $_.ProcessId }") or '(none)')

print('\n=== bridge.out 尾部 ===')
lines = open(r'C:\qq-bridge\logs\bridge.out', encoding='utf-8', errors='replace').read().splitlines()
for l in lines[-16:]:
    print(' ', l[:190])
