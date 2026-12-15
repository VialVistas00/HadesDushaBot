# -*- coding: utf-8 -*-
import json, os, re, subprocess, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def sh(cmd, t=60):
    r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd],
                       capture_output=True, text=True, timeout=t,
                       encoding='utf-8', errors='replace')
    return ((r.stdout or '') + (r.stderr or '')).strip()

print('=== bridge.out 修改时间 ===')
p = r'C:\qq-bridge\logs\bridge.out'
print(time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))), os.path.getsize(p), 'bytes')
print('现在:', time.strftime('%H:%M:%S'))

print('\n=== bridge 进程 ===')
print(sh("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | "
         "Where-Object { $_.CommandLine -like '*bridge.js*' } | "
         "ForEach-Object { 'pid=' + $_.ProcessId }") or '(none)')

print('\n=== 用新 token 探 DSH ===')
tok = re.findall(r'token=([A-Za-z0-9_\-]+)',
                 open(r'C:\qq-bridge\logs\dshweb.out', encoding='utf-8', errors='replace').read())[-1]
for name, url in (('url-token', f'http://127.0.0.1:3080/?token={tok}'),
                  ('bearer', 'http://127.0.0.1:3080/api/sessions')):
    req = urllib.request.Request(url)
    req.add_header('Authorization', 'Bearer ' + tok)
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            print(f'  {name}: {r.status}  {r.read()[:120]}')
    except Exception as e:
        print(f'  {name}: {type(e).__name__} {e}')

print('\n=== config 里的 token ===')
cfg = json.load(open(r'C:\qq-bridge\config.json', encoding='utf-8'))
print('  dsh.authToken =', cfg['dsh']['authToken'])
print('  dsh.baseUrl   =', cfg['dsh']['baseUrl'])
print('  token 与 dshweb.out 一致:', cfg['dsh']['authToken'] == tok)

print('\n=== 最近 bridge 日志（按文件末尾 6 行）===')
lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
for l in lines[-6:]:
    print(' ', l[:180])
