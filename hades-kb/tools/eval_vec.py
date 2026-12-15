#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
向量检索 vs 现有 FTS5 的对比评测。

两组评测：
  A 组（定量，客观可判）：以 recipe_lib 的条目标题为答案，用"用户口气"造问法，
                         算 Recall@1 / @5 / @10 —— 两边同一批 query、同一批正确答案。
  B 组（定性，真实分布）：直接喂群里的真实问法，并排输出两边的 top-5 让人看。

用法：
    python tools/eval_vec.py             # A + B
    python tools/eval_vec.py --only-b    # 只看真实问法

产物：_work/vec_eval.md
"""
import argparse, json, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB_DIR = HERE.parent
INDEX = KB_DIR / "index"
MODEL_DIR = KB_DIR / "models" / "bge-m3"
sys.path.insert(0, str(KB_DIR))

TAG_RE = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')

# 从真实群聊里抽的问法（原文，未加工）—— 这批最能代表"词面匹配打不过语义"的场景
REAL_QUERIES = [
    '杖1特攻打特效还是物理',
    '盾3特攻的伤害',
    '盾3盾2写反了',
    '剑3',
    '盾3冲撞强化投盾和剑3格挡吗',
    '哈迪斯1 50热推荐武器bd',
    '哈迪斯2里 提高祝福稀有度的塔罗牌会影响赋能祝福的出现概率吗？',
    '哈迪斯2里暗影之炬火1形态的连续按特技吃攻击速度加成吗？',
    '那个不是盾2卡俄斯形态吗',
    '双重祝福',
    '矛 第二形态 阿喀琉斯',
    '倪克斯 图鉴 夜之女神',
    '卡戎 送礼 最后 好感 上限 仙酒',
    '奥德修斯 伴偶 升级 获得 好感',
    'Boss房间 伴偶 不能召唤 禁用',
    '武器形态界面 解锁 武器架 泰坦之血',
    '关羽形态 怎么解锁',
    '银颅特殊怎么用',
    '宙斯闪电祝福怎么触发',
    '黑暗 和 冥币 怎么刷最快',
]

STOP = {'怎么', '如何', '什么', '哪些', '多少', '是不是', '请问', '一个', '这个', '那个',
        '还是', '可以', '需要', '一下', '的', '了', '吗', '呢', '在', '和', '与'}


def clean(s):
    s = TAG_RE.sub(' ', s or '')
    return re.sub(r'\s{2,}', ' ', s.replace('\\n', ' ')).strip()


class VecSearch:
    def __init__(self, tag='vec', model_dir=MODEL_DIR):
        import numpy as np, faiss, torch
        from sentence_transformers import SentenceTransformer
        self.np = np
        self.meta = [json.loads(l) for l in open(INDEX / f'{tag}_meta.jsonl', encoding='utf-8')]
        # faiss 的 C++ 文件 IO 不认中文路径 → 走内存反序列化
        buf = np.frombuffer(open(INDEX / f'{tag}.hnsw', 'rb').read(), dtype=np.uint8)
        self.index = faiss.deserialize_index(buf)
        self.index.hnsw.efSearch = 128
        dev = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = SentenceTransformer(str(model_dir), device=dev)
        if dev == 'cuda':
            self.model.half()
        self.model.max_seq_length = 256
        self.dev = dev

    def search(self, q, k=10, game=None, pool=200):
        """返回 [(game, id, score, lang, text)]，按 (game,id) 去重"""
        v = self.model.encode([q], normalize_embeddings=True,
                              convert_to_numpy=True).astype('float32')
        scores, idxs = self.index.search(v, pool)
        out, seen = [], set()
        for sc, i in zip(scores[0], idxs[0]):
            if i < 0:
                continue
            m = self.meta[i]
            if game and m['game'] != game:
                continue
            key = (m['game'], m['id'])
            if key in seen:
                continue
            seen.add(key)
            out.append((m['game'], m['id'], float(sc), m['lang'], m['text'][:160]))
            if len(out) >= k:
                break
        return out


def fts_search(q, k=10, game=None):
    from kb import KB
    kb = KB()
    rows = kb.search_text(q, game=game, limit=k * 2)
    out, seen = [], set()
    for r in rows:
        key = (r['game'], r['eid'])
        if key in seen:
            continue
        seen.add(key)
        out.append((r['game'], r['eid'], float(r['score']), r['lang'],
                    clean(r['text'])[:160]))
        if len(out) >= k:
            break
    return out


# ---------------------------------------------------------------- A 组
def build_synthetic_set():
    """用 recipe_lib 的标题造"用户口气"问法，答案是那条 recipe 自己的 id。
    只取在 entries 里真有正文的条目（否则 FTS5 无从命中，评测不公平）。"""
    ent = set()
    for l in open(INDEX / 'entries.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if (d.get('text') or '').strip() and (d.get('file') or '').endswith('.sjson'):
            ent.add((d['game'], d['id']))

    rl = json.load(open(INDEX / 'recipe_lib.json', encoding='utf-8'))
    cases = []
    for g, items in rl.items():
        for k, v in items.items():
            if (g, k) not in ent:
                continue
            title = (v.get('title') or '').strip()
            if not title or title == k:
                continue
            # 用户口气：只说名字/形态名，不带"怎么解锁"这类噪声 —— 与真实问法同构
            cases.append({'game': g, 'answer': k, 'query': title,
                          'title': title, 'kind': v.get('kind'), 'weapon': v.get('weapon')})
    return cases


def run_set_a(vec, limit=600):
    cases = build_synthetic_set()[:limit]
    print(f'[A] 合成集 {len(cases)} 条（源 recipe_lib，答案=该条 id）', flush=True)
    res = {'fts': {1: 0, 5: 0, 10: 0}, 'vec': {1: 0, 5: 0, 10: 0},
           'both_miss': [], 'vec_only': [], 'fts_only': []}
    t_fts = t_vec = 0.0
    detail = []
    for i, c in enumerate(cases):
        q, ans, g = c['query'], c['answer'], c['game']
        t = time.time()
        try:
            fr = fts_search(q, k=10, game=g)
        except Exception:
            fr = []
        t_fts += time.time() - t
        t = time.time()
        vr = vec.search(q, k=10, game=g)
        t_vec += time.time() - t

        f_hit = next((j + 1 for j, r in enumerate(fr) if r[1] == ans), None)
        v_hit = next((j + 1 for j, r in enumerate(vr) if r[1] == ans), None)
        for k in (1, 5, 10):
            if f_hit and f_hit <= k:
                res['fts'][k] += 1
            if v_hit and v_hit <= k:
                res['vec'][k] += 1
        rec = {'q': q, 'ans': ans, 'game': g, 'fts_rank': f_hit, 'vec_rank': v_hit,
               'fts_top': fr[0][1] if fr else None, 'vec_top': vr[0][1] if vr else None}
        detail.append(rec)
        if v_hit and not f_hit:
            res['vec_only'].append(rec)
        if f_hit and not v_hit:
            res['fts_only'].append(rec)
        if not v_hit and not f_hit:
            res['both_miss'].append(rec)
        if (i + 1) % 100 == 0:
            print(f'    {i+1}/{len(cases)}', flush=True)
    res['n'] = len(cases)
    res['t_fts'] = t_fts / max(1, len(cases))
    res['t_vec'] = t_vec / max(1, len(cases))
    res['detail'] = detail
    return res


# ---------------------------------------------------------------- 输出
def write_report(rep, path):
    L = []
    A = rep.get('a')
    if A:
        n = A['n']
        L.append('# 向量检索 vs FTS5 —— 评测报告\n')
        L.append(f'> bge-m3（1024 维，fp16）+ FAISS HNSW ｜ 评测集 {n} 条 ｜ '
                 f'生成于 {time.strftime("%Y-%m-%d %H:%M")}\n')
        L.append('## A 组：定量（答案唯一的 557 条武器形态/图鉴条目）\n')
        L.append('| 指标 | 现有 FTS5 | bge-m3 向量 | 差值 |')
        L.append('|---|---|---|---|')
        for k in (1, 5, 10):
            f = A['fts'][k] / n * 100
            v = A['vec'][k] / n * 100
            L.append(f'| Recall@{k} | {f:.1f}% | {v:.1f}% | **{v-f:+.1f}pt** |')
        L.append(f'| 平均延迟 | {A["t_fts"]*1000:.0f} ms | {A["t_vec"]*1000:.0f} ms | |')
        L.append('')
        L.append(f'- 两边都漏：{len(A["both_miss"])} 条')
        L.append(f'- 只有向量命中、FTS5 漏掉：{len(A["vec_only"])} 条')
        L.append(f'- 只有 FTS5 命中、向量漏掉：{len(A["fts_only"])} 条\n')

        if A['vec_only']:
            L.append('### 向量救回来的（FTS5 完全没找到）\n')
            L.append('| 问法 | 正确答案 | FTS5 首条命中 | 向量排名 |')
            L.append('|---|---|---|---|')
            for r in A['vec_only'][:15]:
                L.append(f'| {r["q"]} | `{r["ans"]}` | {r["fts_top"] or "—"} | #{r["vec_rank"]} |')
            L.append('')
        if A['fts_only']:
            L.append('### FTS5 强于向量的（词面对得上就够了）\n')
            L.append('| 问法 | 正确答案 | 向量首条命中 | FTS5 排名 |')
            L.append('|---|---|---|---|')
            for r in A['fts_only'][:10]:
                L.append(f'| {r["q"]} | `{r["ans"]}` | {r["vec_top"] or "—"} | #{r["fts_rank"]} |')
            L.append('')

    B = rep.get('b')
    if B:
        L.append('## B 组：定性（真实群聊问法，并排看召回）\n')
        L.append('FTS5 = 现在线上跑的检索；向量 = bge-m3。只列首条，看它认不认得这个说法。\n')
        L.append('| 问法 | 现有 FTS5 首条 | 向量首条 |')
        L.append('|---|---|---|')
        for r in B:
            f = r['fts'][0] if r['fts'] else None
            v = r['vec'][0] if r['vec'] else None
            fs = f'`{f[1]}` ({f[2]:.1f})' if f else '— 无结果'
            if v:
                vs = f'`{v[1]}` ({v[2]:.2f})'
            else:
                vs = '—'
            L.append(f'| {r["q"]} | {fs} | {vs} |')
        L.append('')
        L.append('### 重点看这几条：FTS5 空手返回、向量能找到的\n')
        for r in B:
            if not r['fts'] and r['vec']:
                v = r['vec'][0]
                L.append(f'**{r["q"]}**')
                L.append(f'- FTS5：没有检索到任何条目')
                L.append(f'- 向量：`{v[1]}`（{v[0]}，cos={v[2]:.2f}）→ {v[4][:100]}')
                L.append('')

    Path(path).write_text('\n'.join(L), encoding='utf-8')
    print(f'报告已写入 {path}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only-b', action='store_true')
    ap.add_argument('--limit', type=int, default=600)
    ap.add_argument('--out', default=str(Path(KB_DIR).parent / '_work' / 'vec_eval.md'))
    a = ap.parse_args()

    rep = {}
    print('加载向量库…', flush=True)
    vec = VecSearch()

    if not a.only_b:
        rep['a'] = run_set_a(vec, limit=a.limit)

    print('[B] 真实问法并排对比…', flush=True)
    B = []
    for q in REAL_QUERIES:
        try:
            fr = fts_search(q, k=5)
        except Exception as e:
            fr = []
        vr = vec.search(q, k=5)
        B.append({'q': q, 'fts': fr, 'vec': vr})
        print(f'    {q[:30]:32s} FTS={len(fr)} VEC={len(vr)}', flush=True)
    rep['b'] = B

    write_report(rep, a.out)


if __name__ == '__main__':
    main()
