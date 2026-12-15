# -*- coding: utf-8 -*-
"""验证两个 provider 的可用额度 + 看 qq-chat preset 文件。只读。"""
import os, io, sys, json, re, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PROF = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
t = open(PROF, encoding='utf-8', errors='replace').read()

print('=== provider 段原文 ===')
m = re.search(r'providers:\s*\n([\s\S]{0,1500}?)\n\s{0,4}\w+:\s*\n\s{0,8}name:', t)
seg = t[t.find('providers:'): t.find('providers:') + 1200] if 'providers:' in t else ''
print(seg[:1200])

print()
print('=== 环境变量里的 key（只看是否存在/前缀）===')
for k in ('DEEPSEEK_API_KEY', 'PACKYAPI_API_KEY', 'TRAE_API_KEY', 'WORKBUDDY_API_KEY'):
    v = os.environ.get(k)
    print(f'  {k}: ' + (f'{v[:6]}…（{len(v)} 字符）' if v else '<未设置>'))

# 也尝试从用户级环境变量读（进程可能没继承）
def user_env(name):
    try:
        import subprocess
        out = subprocess.run(['powershell', '-NoProfile', '-Command',
                              f'[Environment]::GetEnvironmentVariable("{name}","User")'],
                             capture_output=True, timeout=15)
        return (out.stdout or b'').decode('utf-8', 'replace').strip()
    except Exception as e:
        return f'<{e}>'

print()
print('=== 用户级环境变量 ===')
for k in ('DEEPSEEK_API_KEY', 'PACKYAPI_API_KEY'):
    v = user_env(k)
    print(f'  {k}: ' + (f'{v[:6]}…（{len(v)} 字符）' if v and not v.startswith('<') else repr(v)[:40]))


def probe(name, base, key):
    if not key:
        print(f'  {name}: 无 key，跳过')
        return
    for path in ('/models', '/chat/completions'):
        url = base.rstrip('/') + path
        try:
            if path == '/models':
                req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + key})
                with urllib.request.urlopen(req, timeout=15) as r:
                    body = r.read().decode('utf-8', 'replace')
                    print(f'  {name} {path}: {r.status} {body[:120]}')
            else:
                data = json.dumps({'model': 'deepseek-flash',
                                   'messages': [{'role': 'user', 'content': 'ping'}],
                                   'max_tokens': 4}).encode()
                req = urllib.request.Request(url, data=data, headers={
                    'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
                with urllib.request.urlopen(req, timeout=25) as r:
                    print(f'  {name} {path}: {r.status} OK')
        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8', 'replace')[:200]
            print(f'  {name} {path}: HTTP {e.code} {body}')
        except Exception as e:
            print(f'  {name} {path}: {type(e).__name__}: {e}')


print()
print('=== 额度探测 ===')
dk = os.environ.get('DEEPSEEK_API_KEY') or user_env('DEEPSEEK_API_KEY')
pk = os.environ.get('PACKYAPI_API_KEY') or user_env('PACKYAPI_API_KEY')
probe('deepseek', 'https://api.deepseek.com/v1', dk)
probe('packyapi', 'https://cf.api.fan/v1', pk)

print()
print('=== qq-chat.patch.yml 头 25 行 ===')
p = r'C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\presets\qq-chat.patch.yml'
if os.path.isfile(p):
    lines = open(p, encoding='utf-8', errors='replace').read().split('\n')
    print('  行数', len(lines))
    for i, l in enumerate(lines[:25], 1):
        print(f'   {i:3d}| {l[:120]}')
else:
    print('  !! 缺失')
