# -*- coding: utf-8 -*-
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PROF = os.path.expanduser(r'~\.dsh\profiles\web')
print('profile dir:', PROF, '->', sorted(os.listdir(PROF))[:20])

pj = os.path.join(PROF, 'package.json')
if os.path.exists(pj):
    d = json.load(open(pj, encoding='utf-8'))
    print('\n--- package.json ---')
    print('  name:', d.get('name'))
    print('  dependencies:', json.dumps(d.get('dependencies', {}), ensure_ascii=False)[:500])
    print('  dsh.bundles:', json.dumps(d.get('dsh', {}), ensure_ascii=False)[:800])
else:
    print('package.json MISSING')

print('\n--- node_modules 里的 qq bundle ---')
nm = os.path.join(PROF, 'node_modules')
for name in ('qq-agent-presets', 'qq-mode-console'):
    p = os.path.join(nm, name)
    print(f'  {name}: {"EXISTS" if os.path.exists(p) else "MISSING"}', 
          '->', (os.readlink(p) if os.path.islink(p) else '') if os.path.exists(p) else '')

print('\n--- bundle 目录内容 ---')
b = r'C:\qq-bridge\plugins\qq-agent-presets'
if os.path.isdir(b):
    print(' ', sorted(os.listdir(b))[:15])
    pd = os.path.join(b, 'presets')
    if os.path.isdir(pd):
        print('  presets:', sorted(os.listdir(pd)))
