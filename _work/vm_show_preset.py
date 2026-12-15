# -*- coding: utf-8 -*-
import re

p = r'C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml'
txt = open(p, encoding='utf-8', errors='replace').read()
lines = txt.splitlines()
print('total lines:', len(lines))

# print the mcp-related block
start = None
for i, l in enumerate(lines):
    if re.search(r'mcp', l, re.I):
        start = i
        break
if start is not None:
    lo = max(0, start - 2)
    for l in lines[lo:lo + 45]:
        print(l[:170])
else:
    print('(no mcp section)')

print('\n--- any HADES_KB refs ---')
for i, l in enumerate(lines):
    if 'HADES_KB' in l or 'hades_kb' in l or 'hades-kb' in l:
        print(f'{i}: {l[:170]}')
