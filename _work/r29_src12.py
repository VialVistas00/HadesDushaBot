# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

zh = r'D:\hades-kb\raw\hades2\Game\Text\zh-CN\HelpText.zh-CN.sjson'
t = open(zh, encoding='utf-8', errors='replace').read()
lines = t.split('\n')

for k in ('PlantGLotus', 'OreIMarble', 'MixerGBoss', 'MixerHBoss', 'OreGLime', 'OreFSilver', 'OreHGlassrock', 'PlantQFang'):
    idx = []
    for i, l in enumerate(lines, 1):
        if re.search(r'Id = "' + k + r'"\s*$', l):
            idx.append(i)
    print(f'{k}: Id 行 {idx}')
    for i in idx[:1]:
        for j in range(i - 1, min(len(lines), i + 10)):
            print(f'   {j+1:5d}| {lines[j]}')
        print()

# 检查「暂无」误判来源
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
r = rl.lookup('个人责任是什么效果')
print('=== 检查 ===')
print('id =', r.get('id'))
for f in ('title', 'description', 'answer', 'source'):
    v = r.get(f) or ''
    print(f'{f}: 含暂无? {"暂无" in v} | 含不知道? {"不知道" in v}')
print('flat:', r.get('flat'))
out = rl.format_recipe(r)
print('render 含暂无?', '暂无' in out)
for i, ln in enumerate(out.split('\n'), 1):
    if '暂无' in ln or '不知道' in ln:
        print('  HIT line', i, ':', ln)
