# -*- coding: utf-8 -*-
import os, io, sys, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def show(path, a, b, tag=''):
    print('=' * 78)
    print('FILE:', path, f'[{a}-{b}]', tag)
    if not os.path.isfile(path):
        print('  !! NOT FOUND')
        return
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    for i in range(max(0, a - 1), min(len(lines), b)):
        print(f'{i+1:5d}| {lines[i]}')

H1 = r'D:\hades-kb\raw\hades1'
show(os.path.join(H1, 'Scripts', 'MetaUpgradeData.lua'), 1, 90, 'head / BaseMetaUpgrade')

print()
print('=== grep ShrineUpgrade_ShortTotal in Subtitles ===')
for fp in glob.glob(os.path.join(H1, 'Subtitles', '*.lua')) + glob.glob(os.path.join(H1, 'Subtitles', '**', '*.lua'), recursive=True):
    t = open(fp, encoding='utf-8', errors='replace').read()
    for key in ('BossDifficultyShrineUpgrade', 'HarpyDifficultyShrineUpgrade', 'NoInvulnerabilityShrineUpgrade'):
        for m in re.finditer(re.escape(key) + r'[A-Za-z_]*', t):
            k = m.group(0)
            line_no = t[:m.start()].count('\n') + 1
            print(f'{os.path.basename(fp)}:{line_no} {k}')
    break
