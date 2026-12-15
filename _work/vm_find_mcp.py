# -*- coding: utf-8 -*-
import os, re

ROOTS = [r'C:\Users\HPCT\.dsh', r'C:\qq-bridge']
SKIP = ('node_modules', '.git', '__pycache__', 'logs')

for root in ROOTS:
    if not os.path.isdir(root):
        continue
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            if not fn.lower().endswith(('.json', '.yml', '.yaml', '.toml')):
                continue
            p = os.path.join(dirpath, fn)
            try:
                txt = open(p, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            if 'hades_kb_mcp' in txt or 'HADES_KB_TOKEN' in txt or 'HADES_KB_API' in txt:
                print('=' * 70)
                print(p)
                lines = txt.splitlines()
                for i, l in enumerate(lines):
                    if ('hades_kb_mcp' in l or 'HADES_KB' in l or 'hades-kb' in l
                            or 'mcpServers' in l or '"mcp"' in l):
                        lo, hi = max(0, i - 3), min(len(lines), i + 10)
                        for l2 in lines[lo:hi]:
                            print('   ', l2[:170])
                        print('    ---')
                        break
