# -*- coding: utf-8 -*-
"""校验 YAML、重启 DSH、确认新规则与唤醒配置都已生效。"""
import io, sys, os, time, socket, subprocess, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DSH = r'C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd'


def run(args, timeout=180):
    try:
        r = subprocess.run(args, capture_output=True, timeout=timeout)
        return ((r.stdout or b'').decode('utf-8', 'replace') + (r.stderr or b'').decode('gbk', 'replace')).strip()
    except Exception as e:
        return f'<{e}>'


def up(port):
    s = socket.socket(); s.settimeout(1)
    try:
        s.connect(('127.0.0.1', port)); return True
    except Exception:
        return False
    finally:
        s.close()


print('=== YAML 校验 ===')
print(run(['node', 'check_yaml.mjs'], timeout=60) if os.getcwd().lower().startswith(r'c:\qq-bridge') else '')
print(run(['cmd', '/c', 'cd /d C:\\qq-bridge && node check_yaml.mjs'], timeout=90))

print()
print('=== 当前 wakeConfig（state/social-v2.json）===')
d = json.load(open(r'C:\qq-bridge\state\social-v2.json', encoding='utf-8'))
for k, v in d.get('conversations', {}).items():
    wc = v.get('wakeConfig') or {}
    tr = wc.get('triggers') or {}
    on = [n for n in ('atMention', 'nameMention', 'question', 'poke', 'anyMessage') if tr.get(n)]
    print(f'  {k}: mode={wc.get("mode")} triggers_on={on} keywords={tr.get("keywords")} probability={tr.get("probability")}')

print()
print('=== 重启 DSH ===')
for line in run(['netstat', '-ano']).split('\n'):
    if ':3080 ' in line and 'LISTENING' in line:
        pid = line.split()[-1]
        if pid.isdigit():
            print('  kill', pid, run(['taskkill', '/PID', pid, '/T', '/F'])[:50])
run(['schtasks', '/end', '/tn', 'DSHBoot'])
time.sleep(2)
run(['schtasks', '/run', '/tn', 'DSHBoot'])
for i in range(20):
    time.sleep(2)
    if up(3080):
        print(f'  [OK] 3080 就绪（{2*(i+1)}s）')
        break
else:
    print('  [!!] 3080 未就绪')

print()
print('=== dump-config 校验 ===')
out = run([DSH, '--profile', 'web', '--dump-config'], timeout=200)
for k in ('只有被 @ 才开口', 'replyCheck', '没有 @ 就没有你',
          'keywords: []（一项都不许改', '只管 Hades 的事', '快 —— 群友在等'):
    print(f'  含「{k}」: {k in out}')

print()
print('=== 端口 ===')
for p in (3080, 3100, 3001, 8137):
    print(f'  {p}: ' + ('LISTENING' if up(p) else 'DOWN'))
