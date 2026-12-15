# -*- coding: utf-8 -*-
"""查 Hades 1 里蜜酒（Nectar / GiftPoints）的真实获取途径，并看 turn 是否收尾。"""
import io, sys, os, re, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1'
S = os.path.join(H1, 'Scripts')
ZH = os.path.join(H1, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson')

print('=== hades1 ResourceData: GiftPoints ===')
t = open(os.path.join(S, 'ResourceData.lua'), encoding='utf-8', errors='replace').read()
lines = t.split('\n')
for i, l in enumerate(lines):
    if re.match(r'^\tGiftPoints\s*=\s*$', l):
        for j in range(i, min(len(lines), i + 45)):
            print(f'{j+1:5d}| {lines[j][:150]}')
        break

print()
print('=== zh-CN: GiftPoints / GiftPoints_Details / _Flavor ===')
zt = open(ZH, encoding='utf-8', errors='replace').read()
for key in ('GiftPoints', 'GiftPoints_Details', 'GiftPoints_Flavor', 'GiftPoints_Short'):
    m = re.search(r'Id = "' + re.escape(key) + r'"[^}]{0,160}\}', zt)
    if m:
        ln = zt[:m.start()].count('\n') + 1
        print(f'--- {key} @ {ln}')
        print(m.group(0)[:400])

print()
print('=== turn 状态 ===')
p = r'C:\qq-bridge\state\tool-calls.jsonl'
print('  tool-calls mtime', time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p))), '现在', time.strftime('%H:%M:%S'))
lines2 = [l for l in open(r'C:\qq-bridge\state\bridge.log', encoding='utf-8', errors='ignore').read().split('\n') if l.strip()]
print('  bridge.log 最后 3 行:')
for l in lines2[-3:]:
    print('   ', l[:180])
