# -*- coding: utf-8 -*-
"""
跑基线：把评估集喂给现有系统，看命中率。

跑两路对照：
  路 A  /answer    —— 现在生产链路（混合检索 + 罗列证据）
  路 B  hades_mine —— 新加的深挖工具

注意口径：这里测的是「工具层能不能拿到正确答案所需的证据」，
不是「杜莎最后那句话说得对不对」——后者要跑完整 agent，必须人工判。
"""
import json, os, sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

EV = r'D:\hades-kb\eval\eval_set.json'
API = 'http://127.0.0.1:8137'
TOKEN = os.environ.get('HADES_KB_TOKEN', 'vmdev')
OUT = r'D:\hades-kb\eval\baseline.json'


def api(path, params):
    url = API + path + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url)
    if TOKEN:
        req.add_header('Authorization', 'Bearer ' + TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def run_answer(q, game):
    p = {'q': q, 'limit': 6}
    if game in ('hades1', 'hades2'):
        p['game'] = game
    d = api('/answer', p)
    if not d.get('ok'):
        return ''
    return d.get('reply') or ''


mine_mod = None
try:
    sys.path.insert(0, r'D:\hades-kb\tools')
    import mine as mine_mod
    mine_mod.TOKEN = TOKEN
except Exception as e:
    print('mine 不可用:', e)


def run_mine(q, game):
    if not mine_mod:
        return ''
    try:
        r = mine_mod.mine(q, game=game, want_save=False)
        parts = list(r.get('conclusion') or [])
        for e in (r.get('evidence') or [])[:6]:
            parts.append(e.get('text') or '')
        return '\n'.join(parts)
    except Exception as e:
        return ''


d = json.load(open(EV, encoding='utf-8'))
cases = [c for c in d['cases'] if c.get('layer') != 'L4-trap']
print('可自动判分的题:', len(cases))

results = []
t0 = time.time()
for i, c in enumerate(cases, 1):
    keys = (c['expected'].get('must_contain')
            or c['expected'].get('must_contain_any') or [])
    mustnot = c['expected'].get('must_not_contain') or []
    q, g = c['question'], c.get('game')

    a_text = run_answer(q, g)
    m_text = run_mine(q, g)

    def judge(t):
        if not keys:
            return None
        return any(k in t for k in keys) if t else False

    results.append({
        'id': c['id'], 'layer': c['layer'], 'question': q,
        'keys': keys,
        'answer_hit': judge(a_text),
        'mine_hit': judge(m_text),
        'answer_penalty': any(x in a_text for x in mustnot) if a_text else False,
        'mine_penalty': any(x in m_text for x in mustnot) if m_text else False,
    })
    if i % 20 == 0:
        el = time.time() - t0
        print('  %d/%d  %.0fs  预计还需 %.0fs' % (i, len(cases), el, el / i * (len(cases) - i)))

# 汇总
from collections import defaultdict
stat = defaultdict(lambda: {'n': 0, 'a': 0, 'm': 0})
for r in results:
    s = stat[r['layer']]
    s['n'] += 1
    s['a'] += 1 if r['answer_hit'] else 0
    s['m'] += 1 if r['mine_hit'] else 0

print('\n' + '=' * 58)
print('%-12s %5s %10s %10s' % ('层', '题数', '/answer', 'hades_mine'))
print('-' * 58)
tot_a = tot_m = tot_n = 0
for lay in ('L2-numeric', 'L3-real', 'L5-unlock'):
    if lay not in stat:
        continue
    s = stat[lay]
    print('%-12s %5d %9.1f%% %9.1f%%'
          % (lay, s['n'], s['a'] / s['n'] * 100, s['m'] / s['n'] * 100))
    tot_a += s['a']; tot_m += s['m']; tot_n += s['n']
print('-' * 58)
print('%-12s %5d %9.1f%% %9.1f%%' % ('合计', tot_n,
                                     tot_a / tot_n * 100, tot_m / tot_n * 100))

json.dump({'at': time.strftime('%Y-%m-%dT%H:%M:%S'),
           'total': tot_n,
           'answer_hit': tot_a, 'mine_hit': tot_m,
           'by_layer': {k: dict(v) for k, v in stat.items()},
           'details': results},
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n明细 →', OUT)

# 列出两边都失败的
bad = [r for r in results if not r['answer_hit'] and not r['mine_hit']]
print('\n两路都没中（共 %d 条，前 12）:' % len(bad))
for r in bad[:12]:
    print('  %s [%s] %s' % (r['id'], r['layer'], r['question'][:44]))
    print('        需含: %s' % r['keys'][:3])
