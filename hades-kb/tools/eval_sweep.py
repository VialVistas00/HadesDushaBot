#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
参数扫描：融合权重 × 是否排除剧情字幕。
问题来源：bge-m3 的 top-1 常被剧情对话字幕抢走（NPC_xxx），因为字幕的语言风格
最像"人在说话的问题"。验证把它们排除后 Recall 能到哪。
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
from eval_vec import VecSearch, fts_search, build_synthetic_set

SUBT = ('Subtitles/', '/Subtitles/', 'Subtitles\\')


def is_sub(f):
    return any(s in (f or '') for s in SUBT)


def main():
    vec = VecSearch()
    cases = build_synthetic_set()
    print(f'{len(cases)} 条\n', flush=True)

    # 预计算两路候选
    cache = []
    for i, c in enumerate(cases):
        q, g = c['query'], c['game']
        f = fts_search(q, k=10, game=g)
        v_all = vec.search(q, k=10, game=g)
        v_nosub = [r for r in v_all if not is_sub(
            next((m['file'] for m in vec.meta
                  if m['game'] == r[0] and m['id'] == r[1]), ''))]
        cache.append({'ans': c['answer'], 'f': f, 'v': v_all, 'vns': v_nosub})
        if (i + 1) % 150 == 0:
            print(f'  {i+1}', flush=True)

    def score(vlist, wf, wv, k=60):
        pool = {}
        for tag, rows, w in (('f', x['f'], wf), ('v', vlist, wv)):
            for r, row in enumerate(rows):
                d = pool.setdefault((row[0], row[1]), {'f': None, 'v': None})
                d[tag] = (r + 1) * (1.0 / w if w else 1e9)
        for key in pool:
            d = pool[key]
            s = 0.0
            if d['f'] is not None and wf:
                s += 1.0 / (k + d['f'])
            if d['v'] is not None and wv:
                s += 1.0 / (k + d['v'])
            d['s'] = s
        return [k2 for k2, d in sorted(pool.items(), key=lambda x: -x[1]['s'])]

    n = len(cache)
    print('\n| 权重 fts:vec | 排除字幕 | R@1 | R@5 | R@10 |')
    print('|---|---|---|---|---|')
    for wf, wv in ((0, 1), (1, 1), (1, 2), (1, 3), (1, 4), (2, 1)):
        for nosub in (False, True):
            h = {1: 0, 5: 0, 10: 0}
            for x in cache:
                vlist = x['vns'] if nosub else x['v']
                if not x['f'] and not vlist:
                    continue
                order = score(vlist, wf, wv)
                rank = next((j + 1 for j, kk in enumerate(order) if kk[1] == x['ans']), None)
                if rank:
                    for kk in (1, 5, 10):
                        if rank <= kk:
                            h[kk] += 1
            print(f'| {wf}:{wv} | {"是" if nosub else "否"} | '
                  + ' | '.join(f'{h[k]/n*100:.1f}%' for k in (1, 5, 10)) + ' |')
            sys.stdout.flush()


if __name__ == '__main__':
    main()
