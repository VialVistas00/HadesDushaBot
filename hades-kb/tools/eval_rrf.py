#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三路对比：FTS5 / 纯向量 / RRF 混合。回答"混合是不是真的比单边强"。"""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from eval_vec import VecSearch, fts_search, build_synthetic_set


def rrf_merge(f_rows, v_rows, k=60, exact_bias=0.0, kk=10):
    pool = {}
    for tag, rows in (('f', f_rows), ('v', v_rows)):
        for r, row in enumerate(rows):
            key = (row[0], row[1])
            d = pool.setdefault(key, {'row': row, 'f': None, 'v': None})
            d[tag] = r + 1
    for d in pool.values():
        s = 0.0
        if d['f']:
            s += (1.0 + 2.0 * exact_bias) / (k + d['f'])
        if d['v']:
            s += 1.0 / (k + d['v'])
        if d['f'] and d['v']:
            s *= 1.25
        d['s'] = s
    return sorted(pool.values(), key=lambda d: -d['s'])[:kk]


def main():
    vec = VecSearch()
    cases = build_synthetic_set()
    print(f'评测 {len(cases)} 条\n', flush=True)

    hit = {'fts': {1: 0, 5: 0, 10: 0}, 'vec': {1: 0, 5: 0, 10: 0}, 'rrf': {1: 0, 5: 0, 10: 0}}
    for i, c in enumerate(cases):
        q, ans, g = c['query'], c['answer'], c['game']
        f = fts_search(q, k=10, game=g)
        v = vec.search(q, k=10, game=g)
        r = rrf_merge(f, v)
        for name, rows in (('fts', f), ('vec', v)):
            rank = next((j + 1 for j, x in enumerate(rows) if x[1] == ans), None)
            for kk in (1, 5, 10):
                if rank and rank <= kk:
                    hit[name][kk] += 1
        rank = next((j + 1 for j, x in enumerate(r) if x['row'][1] == ans), None)
        for kk in (1, 5, 10):
            if rank and rank <= kk:
                hit['rrf'][kk] += 1
        if (i + 1) % 100 == 0:
            print(f'  {i+1}/{len(cases)}', flush=True)

    n = len(cases)
    print('\n| 方法 | Recall@1 | Recall@5 | Recall@10 |')
    print('|---|---|---|---|')
    for name, label in (('fts', '现有 FTS5'), ('vec', 'bge-m3 向量'), ('rrf', 'RRF 混合')):
        print(f'| {label} | ' + ' | '.join(f'{hit[name][k]/n*100:.1f}%' for k in (1, 5, 10)) + ' |')


if __name__ == '__main__':
    main()
