# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

lib = json.load(open(r'D:\数据文件\项目\Hades杜莎bot\hades-kb\index\recipe_lib.json', encoding='utf-8'))
hit = []
for g, items in lib.items():
    for rid, r in items.items():
        blob = " ".join([r.get('title') or '', r.get('description') or ''] +
                        [str(a) for a in (r.get('aliases') or [])])
        if '纱线' in blob or '阿里阿德涅' in blob:
            hit.append((g, rid, r.get('title'), (r.get('aliases') or [])[:5]))
print('recipe_lib 里含「纱线/阿里阿德涅」的条目:', len(hit))
for h in hit[:8]:
    print('  ', h)

# term_map 里有没有
tm = json.load(open(r'D:\数据文件\项目\Hades杜莎bot\hades-kb\index\term_map.json', encoding='utf-8'))
for k in ('纱线', '阿里阿德涅', '稀有度'):
    print(f'term_map["{k}"] =', tm.get(k))
