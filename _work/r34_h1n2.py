# -*- coding: utf-8 -*-
import io, sys, os, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

S = r'D:\hades-kb\raw\hades1\Scripts'
ZH = r'D:\hades-kb\raw\hades1\Game\Text\zh-CN\HelpText.zh-CN.sjson'

print('=== hades1 Scripts 里 Nectar / GiftPoints 定义与掉落 ===')
n = 0
for fn in sorted(os.listdir(S)):
    if not fn.endswith('.lua'):
        continue
    t = open(os.path.join(S, fn), encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'(?:^|\n)\s*(?:\w+\.)?(Nectar|GiftPoints)\b[^\n]{0,80}', t):
        ln = t[:m.start()].count('\n') + 1
        line = t.split('\n')[ln - 1].strip()
        print(f'  {fn}:{ln}  {line[:140]}')
        n += 1
        if n > 30:
            break
    if n > 30:
        break

print()
print('=== zh-CN 里 Nectar / GiftPoints 文本 ===')
zt = open(ZH, encoding='utf-8', errors='replace').read()
for key in ('GiftPoints', 'Nectar', 'GiftPoints_Short', 'GiftPoints_Details'):
    for m in list(re.finditer(r'Id = "' + re.escape(key) + r'"[^}]{0,200}\}', zt))[:1]:
        ln = zt[:m.start()].count('\n') + 1
        print(f'--- {key} @ {ln}'); print(m.group(0)[:350])

print()
print('=== turn 状态 ===')
print('  now', time.strftime('%H:%M:%S'))
p = r'C:\qq-bridge\state\tool-calls.jsonl'
print('  tool-calls mtime', time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))))
lines2 = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
for l in lines2[-3:]:
    print('   ', l[:170])
