# -*- coding: utf-8 -*-
import os, io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

H1 = r'D:\hades-kb\raw\hades1\Scripts'
files = [f for f in os.listdir(H1) if f.endswith('.lua')]
PATS = ['ClearedCerberus', 'CerberusTreat', 'CerberusKill', 'CerberusFed', 'Treat']

for pat in PATS:
    print('\n' + '#' * 70)
    print('###', pat)
    n = 0
    for fn in sorted(files):
        fp = os.path.join(H1, fn)
        t = open(fp, encoding='utf-8', errors='replace').read()
        for m in re.finditer(re.escape(pat), t):
            ln = t[:m.start()].count('\n') + 1
            line = t.split('\n')[ln - 1].strip()
            print(f'  {fn}:{ln}  {line[:170]}')
            n += 1
            if n > 30:
                print('  ... truncated')
                break
        if n > 30:
            break
