# -*- coding: utf-8 -*-
import os, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DATA = r'D:\hades-kb\data'
TARGETS = {'sys_yarn_rarity_boost', 'val_yarn_final', 'h1_cerberus_treat'}

for fn in sorted(os.listdir(DATA)):
    if not fn.endswith('.json'):
        continue
    fp = os.path.join(DATA, fn)
    try:
        doc = json.loads(open(fp, encoding='utf-8').read())
    except Exception as e:
        print('skip', fn, e)
        continue
    for e in doc.get('entries', []):
        if not isinstance(e, dict):
            continue
        if e.get('id') in TARGETS:
            print('=' * 70)
            print('FILE:', fn)
            print(json.dumps(e, ensure_ascii=False, indent=2))
