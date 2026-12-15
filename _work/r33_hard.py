# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml'
t = open(P, encoding='utf-8').read()
j = t.find('prefix:', t.find('preset-hades-qa'))
seg = t[j:j + 32000]

print('=== 【硬规则】段前后 2600 字符 ===')
k = seg.find('【硬规则】')
print(seg[max(0, k - 900): k + 1700] if k > 0 else '未找到')

print()
print('=== prefix 总长（到 preset END）===')
end = t.find('# === hades-qa preset END ===', j)
print('  prefix 起', j, '到 preset END', end, '=> 长度约', end - j)

print()
print('=== 源 agent.cordis.yml 是否有 prefix / personas ===')
S = r'C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
c = open(S, encoding='utf-8').read()
print('  大小', len(c), '| 含 "prefix:"', 'prefix:' in c, '| 含 硬规则', '硬规则' in c)
idx = c.find('prefix:')
if idx > 0:
    print('  --- 源 prefix 起始 600 字符 ---')
    print(c[idx:idx + 600])
