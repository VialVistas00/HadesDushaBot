# -*- coding: utf-8 -*-
"""合并前校验：data 两个新文件的 JSON 合法性 + merge_faq.py 语法 + 幂等检查。"""
import json, os, py_compile, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KB = r'D:\hades-kb'
files = [
    os.path.join(KB, 'data', 'gap29_hades1_contracts.json'),
    os.path.join(KB, 'data', 'gap29_hades2_aspects.json'),
]
total = 0
for fp in files:
    doc = json.loads(open(fp, encoding='utf-8').read())
    ents = doc.get('entries', [])
    total += len(ents)
    print(f'[OK] {os.path.basename(fp)}: {len(ents)} 条')
    for e in ents:
        miss = [k for k in ('id', 'title', 'kind', 'game', 'description', 'sources') if not e.get(k)]
        flat_ok = isinstance(e.get('flat'), list) and e['flat']
        print(f"   - {e['id']:<30} kind={e.get('kind'):<10} desc={len(e.get('description','')):>4}字 "
              f"flat={len(e.get('flat') or [])} src={len(e.get('sources') or [])} "
              + ('MISS:' + ','.join(miss) if miss else '') + ('' if flat_ok else ' FLAT_ISSUE'))

py_compile.compile(os.path.join(KB, 'tools', 'merge_faq.py'), doraise=True)
print('[OK] merge_faq.py 语法通过')
print('总条数:', total)

# 库内现存 id 对照
lib = json.loads(open(os.path.join(KB, 'index', 'recipe_lib.json'), encoding='utf-8').read())
for fp in files:
    for e in json.loads(open(fp, encoding='utf-8').read())['entries']:
        g = e['game']
        old = lib.get(g, {}).get(e['id'])
        print(f"   {g}/{e['id']}: 库内{'有' if old else '无'}旧条目"
              + (f" kind={old.get('kind')}" if old else ''))
