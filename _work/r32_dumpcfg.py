# -*- coding: utf-8 -*-
"""用 dsh --dump-config 验证 intern provider 与默认模型是否真的被加载。"""
import io, sys, subprocess, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DSH = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'
try:
    r = subprocess.run([DSH, '--profile', 'web', '--dump-config'],
                       capture_output=True, timeout=180)
    out = (r.stdout or b'').decode('utf-8', 'replace')
    err = (r.stderr or b'').decode('utf-8', 'replace')
except Exception as e:
    out, err = '', f'<{e}>'

print('stdout 长度', len(out), '| stderr 长度', len(err))
if err.strip():
    print('--- stderr 前 600 ---')
    print(err[:600])

lines = out.split('\n')
print()
print('=== 含 intern / baseURL / agent-default 的行 ===')
n = 0
for i, l in enumerate(lines, 1):
    if re.search(r'intern|discovery-api|agent-default|apiKeyEnv', l):
        print(f'{i:5d}| {l.strip()[:150]}')
        n += 1
        if n > 40:
            print('  …')
            break

print()
print('=== 是否出现 intern / deepseek-v4.1-flash-1017 ===')
print('  含 "intern":', 'intern' in out)
print('  含 "discovery-api.intern-ai.org.cn":', 'discovery-api.intern-ai.org.cn' in out)
print('  含 "deepseek-v4.1-flash-1017":', 'deepseek-v4.1-flash-1017' in out)
