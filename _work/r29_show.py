# -*- coding: utf-8 -*-
import os, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

DATA = r'D:\hades-kb\data'
targets = [
    ('hades1', 'BossDifficultyShrineUpgrade'),
    ('hades1', 'HarpyDifficultyShrineUpgrade'),
    ('hades1', 'NoInvulnerabilityShrineUpgrade'),
    ('hades2', 'StaffClearCastAspect'),
    ('hades2', 'StaffSelfHitAspect'),
    ('hades2', 'MixerGBoss'),
    ('hades2', 'StaffRaiseDeadAspect'),
    ('hades2', 'PlantQFang'),
    ('hades2', 'DaggerBlockAspect'),
    ('hades2', 'OreHGlassrock'),
]

print('=== data dir ===')
for f in sorted(os.listdir(DATA)):
    p = os.path.join(DATA, f)
    print(f, os.path.getsize(p))

print()
print('=== search entries ===')
files = {}
for f in sorted(os.listdir(DATA)):
    if not f.endswith('.json'):
        continue
    p = os.path.join(DATA, f)
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception as e:
        print('LOAD FAIL', f, e)
        continue
    entries = d if isinstance(d, list) else d.get('entries', d.get('items', []))
    if isinstance(entries, dict):
        entries = list(entries.values())
    for e in entries:
        if not isinstance(e, dict):
            continue
        eid = e.get('id', '')
        for g, tid in targets:
            if eid == tid or str(eid).startswith(tid):
                files.setdefault((g, tid), []).append(f)
                print('-' * 70)
                print('FILE:', f, '| game:', e.get('game'), '| id:', eid)
                print(json.dumps(e, ensure_ascii=False, indent=2))
print()
print('=== map ===')
for k, v in files.items():
    print(k, '->', v)
missing = [t for t in targets if t not in files]
print('NOT FOUND:', missing)
