# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H2 = r'D:\hades-kb\raw\hades2'
S = os.path.join(H2, 'Scripts')

def find_def(name):
    pat = re.compile(r'^\s*' + re.escape(name) + r'\s*=\s*$', re.M)
    out = []
    for dirpath, dirnames, filenames in os.walk(S):
        for fn in filenames:
            if not fn.endswith('.lua'):
                continue
            fp = os.path.join(dirpath, fn)
            t = open(fp, encoding='utf-8', errors='replace').read()
            for m in pat.finditer(t):
                ln = t[:m.start()].count('\n') + 1
                out.append((os.path.relpath(fp, H2), ln, t, m.start()))
    return out

def show_around(rel, ln, t, start, n=60):
    lines = t.split('\n')
    print('=' * 78)
    print(f'{rel}:{ln}')
    for i in range(ln - 1, min(len(lines), ln - 1 + n)):
        print(f'{i+1:5d}| {lines[i]}')

for name in ('MixerGBoss', 'PlantQFang', 'OreHGlassrock'):
    hits = find_def(name)
    print(f'\n### {name}: {len(hits)} definition(s)')
    for rel, ln, t, st in hits[:2]:
        show_around(rel, ln, t, st)

print()
print('=== zh-CN tooltip lookup ===')
zh = os.path.join(H2, 'Game', 'Text', 'zh-CN')
keys = ['OreHGlassrockIcon', 'MixerGBossIcon', 'PlantQFangIcon',
        'OreHGlassrock', 'MixerGBoss', 'PlantQFang']
for fn in ('TraitText.zh-CN.sjson', 'HelpText.zh-CN.sjson', 'CodexText.zh-CN.sjson', 'ScreenText.zh-CN.sjson'):
    fp = os.path.join(zh, fn)
    if not os.path.isfile(fp):
        continue
    t = open(fp, encoding='utf-8', errors='replace').read()
    for k in keys:
        if k not in t:
            continue
        for m in list(re.finditer(re.escape(k), t))[:2]:
            s = m.start()
            # 往前找块起点
            bs = t.rfind('\n    {', 0, s)
            seg = t[bs:bs + 700] if bs > 0 else t[s:s + 700]
            ln = t[:s].count('\n') + 1
            print(f'\n-- {fn}:{ln} key={k}')
            print(seg[:700])
