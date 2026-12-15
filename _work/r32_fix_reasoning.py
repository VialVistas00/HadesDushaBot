# -*- coding: utf-8 -*-
"""reasoningEffort: off -> none（Intern AI 只接受 none/minimal/low/medium/high）。"""
import io, sys, re, json, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
TS = time.strftime('%Y%m%d-%H%M%S')

# 1) profile
P = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
t = open(P, encoding='utf-8').read()
n_before = t.count('reasoningEffort: off')
t2 = t.replace('reasoningEffort: off', 'reasoningEffort: none')
open(P + f'.bak-rsn-{TS}', 'w', encoding='utf-8').write(t)
open(P, 'w', encoding='utf-8').write(t2)
print(f'[profile] reasoningEffort: off 出现 {n_before} 次 -> 全部改为 none')

# 2) bridge config
C = r'C:\qq-bridge\config.json'
cfg = json.load(open(C, encoding='utf-8'))
print('[bridge] 改前 dsh.reasoningEffort =', cfg.get('dsh', {}).get('reasoningEffort'))
cfg.setdefault('dsh', {})['reasoningEffort'] = 'none'
json.dump(cfg, open(C, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('[bridge] 改后 dsh.reasoningEffort =', cfg['dsh']['reasoningEffort'],
      '| provider =', cfg['dsh'].get('provider'), '| model =', cfg['dsh'].get('model'))

# 3) 复核
t3 = open(P, encoding='utf-8').read()
i = t3.find('agent-default-model')
print('\n=== profile 里 agent-default-model 块 ===')
print('\n'.join(t3[i - 6:i + 160].split('\n')[:8]))
