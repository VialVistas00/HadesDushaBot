# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H2 = r'D:\hades-kb\raw\hades2'
zh = os.path.join(H2, 'Game', 'Text', 'zh-CN', 'HelpText.zh-CN.sjson')
t = open(zh, encoding='utf-8', errors='replace').read()

for k in ('OreGLime', 'OreFSilver', 'PlantGLotus', 'OreHGlassrock'):
    m = re.search(r'Id = "' + k + r'"\n\s+DisplayName = "([^"]*)"\n\s+Description = "([^"]*)"', t)
    print(f'{k}: ' + ('name=' + m.group(1) + ' | desc=' + m.group(2) if m else 'NOT FOUND'))

print()
print('=== recipe_lookup.py location ===')
tools = r'D:\hades-kb\tools'
for f in sorted(os.listdir(tools)):
    print(' ', f, os.path.getsize(os.path.join(tools, f)))
