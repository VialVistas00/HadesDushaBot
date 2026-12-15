# -*- coding: utf-8 -*-
"""核对盾（Aegis/Shield）形态编号映射，检查盾2/盾3 是否写反。"""
import os, json, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KB = r'D:\hades-kb'
lib = json.loads(open(os.path.join(KB, 'index', 'recipe_lib.json'), encoding='utf-8').read())

print('=== 库内所有含「盾」「Aegis」「Shield」的条目 ===')
for g in ('hades1', 'hades2'):
    for rid, r in lib.get(g, {}).items():
        blob = ' '.join([str(rid), r.get('title') or '', ' '.join(r.get('aliases') or [])])
        if any(k in blob for k in ('盾', 'Aegis', 'Shield', 'Beowulf', 'Chaos', 'Zeus')):
            if 'Shield' in rid or 'Aegis' in rid or '盾' in (r.get('title') or '') or any('盾' in a for a in (r.get('aliases') or [])):
                print(f'\n[{g}] {rid} | kind={r.get("kind")} | weapon={r.get("weapon")}')
                print('  title:', r.get('title'))
                print('  aliases:', r.get('aliases'))
                d = r.get('description') or ''
                print('  desc:', d[:300])
                fl = r.get('flat')
                print('  flat:', fl if isinstance(fl, list) else type(fl).__name__)
