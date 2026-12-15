# -*- coding: utf-8 -*-
"""核实：纱线到底走哪条路径？Interactables.lua:658 附近 + 谁在引用 TemporaryBoonRarityTrait。"""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SCRIPTS = r'D:\数据文件\项目\Hades杜莎bot\hades-kb\raw\hades1\Scripts'


def read(fn):
    p = os.path.join(SCRIPTS, fn)
    return open(p, encoding='utf-8', errors='ignore').read() if os.path.exists(p) else ''


print('=== Interactables.lua 648-672 ===')
txt = read('Interactables.lua')
if txt:
    for i, l in enumerate(txt.split('\n')[647:672], 1):
        print('%6d| %s' % (647 + i, l.rstrip()[:150]))

print('\n=== 谁引用 TemporaryBoonRarityTrait ===')
for fn in sorted(os.listdir(SCRIPTS)):
    if not fn.endswith('.lua'):
        continue
    t = read(fn)
    for i, l in enumerate(t.split('\n'), 1):
        if 'TemporaryBoonRarityTrait' in l:
            print('  %s:%d  %s' % (fn, i, l.strip()[:140]))

print('\n=== AddSuperRarityBoost 的调用点 ===')
for fn in sorted(os.listdir(SCRIPTS)):
    if not fn.endswith('.lua'):
        continue
    t = read(fn)
    for i, l in enumerate(t.split('\n'), 1):
        if 'AddSuperRarityBoost' in l:
            print('  %s:%d  %s' % (fn, i, l.strip()[:140]))
