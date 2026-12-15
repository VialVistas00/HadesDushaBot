#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
混合检索：FTS5（BM25）+ bge-m3 向量，RRF 融合。

为什么是混合而不是替换：
  · 数值 / 解锁条件 / Id 类查询必须精确匹配，向量在这类问题上会把"盾2"和"盾3"混成一个语义簇；
  · 口语 / 黑话 / 跨语言问法必须走向量，FTS5 的 2-gram 命不中；
  · 两者排名做 RRF（Reciprocal Rank Fusion）融合，k=60，不需要调权重。

用法（作为库）：
    from tools.hybrid_search import HybridKB
    kb = HybridKB()
    rows = kb.search("盾3特攻的伤害是多少", k=8)

用法（命令行）：
    python tools/hybrid_search.py "杖1特攻打特效还是物理" --k 6
    python tools/hybrid_search.py "盾3" --compare       # 并排打印三路结果
"""
import argparse, json, re, sys, threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB_DIR = HERE.parent
INDEX = KB_DIR / "index"
MODEL_DIR = KB_DIR / "models" / "bge-m3"
sys.path.insert(0, str(KB_DIR))

TAG_RE = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')
LAT_ID = re.compile(r'\b[A-Z][A-Za-z0-9]{3,}\b')   # 形似 Lua 标识符的查询
PREF_LANG = ("zh-CN", "en", "zh-TW")               # 与 kb.py 保持一致

# 每个线程独立的 sqlite 连接（kb.KB 的连接不能跨线程共享）
_FTS_LOCAL = threading.local()
_ENCODE_LOCK = threading.Lock()


def fts_kb():
    inst = getattr(_FTS_LOCAL, 'kb', None)
    if inst is None:
        from kb import KB
        inst = KB()
        _FTS_LOCAL.kb = inst
    return inst


def clean(s):
    s = TAG_RE.sub(' ', s or '')
    return re.sub(r'\s{2,}', ' ', s.replace('\\n', ' ')).strip()


def load_faiss(path):
    """faiss 的 C++ 文件 IO 不认中文路径，统一走内存反序列化。"""
    import faiss, numpy as np
    buf = np.frombuffer(open(path, 'rb').read(), dtype=np.uint8)
    return faiss.deserialize_index(buf)


class HybridKB:
    def __init__(self, tag='vec', use_gpu=True, rrf_k=60, model_dir=None):
        self.rrf_k = rrf_k
        self.tag = tag
        self.use_gpu = use_gpu
        self.model_dir = model_dir or MODEL_DIR
        self._vec = None
        self._model = None
        self._meta = None
        self._zh = None

    # ---- 向量侧懒加载：不起检索进程的时候不占显存
    @property
    def model(self):
        if self._model is None:
            import torch
            from sentence_transformers import SentenceTransformer
            dev = 'cuda' if (self.use_gpu and torch.cuda.is_available()) else 'cpu'
            m = SentenceTransformer(str(self.model_dir), device=dev)
            if dev == 'cuda':
                m.half()
            m.max_seq_length = 256
            self._model = (m, dev)
        return self._model

    @property
    def vec(self):
        if self._vec is None:
            import faiss, json as _json, numpy as np
            self._meta = [_json.loads(l) for l in
                          open(INDEX / f'{self.tag}_meta.jsonl', encoding='utf-8')]
            idx = load_faiss(INDEX / f'{self.tag}.hnsw')
            idx.hnsw.efSearch = 128
            self._vec = idx
        return self._vec

    @property
    def meta(self):
        if self._meta is None:
            self.vec          # 触发同时加载
        return self._meta

    @property
    def zh_map(self):
        """(game, id) → 该条目的 zh-CN 版本。
        向量召回里英文版常常挤掉中文版（英文正文更短更"标准"），
        所以命中的是哪个语言不重要，最后统一回填中文正文。"""
        if self._zh is None:
            m = {}
            for x in self.meta:
                if x['lang'] == 'zh-CN':
                    m[(x['game'], x['id'])] = x
            self._zh = m
        return self._zh

    def _localize(self, rows):
        zh = self.zh_map
        for r in rows:
            if r['lang'] == 'zh-CN':
                continue
            alt = zh.get((r['game'], r['eid']))
            if alt:
                r['lang'] = 'zh-CN'
                r['file'] = alt['file']
                r['text'] = alt['text']
                r['inherit'] = alt.get('inherit', '')
        return rows

    def vector_rank(self, q, game=None, pool=200):
        import numpy as np
        model, _ = self.model
        with _ENCODE_LOCK:                     # GPU 推理串行化，避免并发抢显存
            v = model.encode([q], normalize_embeddings=True,
                             convert_to_numpy=True).astype('float32')
        scores, idxs = self.vec.search(v, pool)
        out, seen = [], {}
        for sc, i in zip(scores[0], idxs[0]):
            if i < 0:
                continue
            m = self._meta[i]
            if game and m['game'] != game:
                continue
            key = (m['game'], m['id'])
            if key in seen:
                # 同一概念的多语言版本：保留第一条（分数最高），
                # 但正文优先用 zh-CN —— 群众问中文，回英文原文不好看
                cur = seen[key]
                if m['lang'] == 'zh-CN' and cur['lang'] != 'zh-CN':
                    cur['lang'] = m['lang']
                    cur['file'] = m['file']
                    cur['text'] = m['text']
                continue
            item = {'game': m['game'], 'eid': m['id'], 'lang': m['lang'],
                    'file': m['file'], 'inherit': m.get('inherit', ''),
                    'text': m['text'], 'vscore': float(sc)}
            seen[key] = item
            out.append(item)
        return out

    def fts_rank(self, q, game=None, limit=100):
        rows = fts_kb().search_text(q, game=game, limit=limit)
        return [{'game': r['game'], 'eid': r['eid'], 'lang': r['lang'],
                 'file': r['file'], 'inherit': r.get('inherit', ''),
                 'text': clean(r['text']),
                 'fscore': float(r['score'])} for r in rows]

    def search(self, q, k=8, game=None, alpha=None):
        """alpha=None 走 RRF；给 0~1 则是加权和（alpha 越大越偏向量）"""
        f = self.fts_rank(q, game=game)
        v = self.vector_rank(q, game=game)

        # 硬信号：查询里带 Lua 标识符 / 纯数字问法时，FTS5 的精确性必须压过语义
        exact_bias = 1.0 if LAT_ID.search(q) else 0.0

        pool = {}
        for name, rows, fld in (('fts', f, 'fscore'), ('vec', v, 'vscore')):
            for r, row in enumerate(rows):
                key = (row['game'], row['eid'])
                d = pool.setdefault(key, dict(row))
                d[f'{name}_rank'] = r + 1
                d[fld] = row[fld]

        for d in pool.values():
            fr = d.get('fts_rank')
            vr = d.get('vec_rank')
            if alpha is None:
                s = 0.0
                if fr:
                    s += (1.0 + 2.0 * exact_bias) / (self.rrf_k + fr)
                if vr:
                    # 权重 1:2 —— 扫描结果里这条最好（R@1 48.5% / R@5 77.3% / R@10 86.4%）
                    s += 2.0 / (self.rrf_k + vr)
                d['rrf'] = s
            else:
                # 归一化后加权
                d['rrf'] = (alpha * (d.get('vscore') or 0.0)
                            + (1 - alpha) * (d.get('fscore') or 0.0) / 30.0)
            # 两路都命中 = 强共识，小幅加成
            if fr and vr:
                d['rrf'] *= 1.25
            # 语言优先：其余 13 种语言是同一 id 的译文，整体下沉，别把中文版本挤掉
            if d.get('lang') not in PREF_LANG:
                d['rrf'] *= 0.6

        ordered = sorted(pool.values(), key=lambda d: -d['rrf'])[:k]
        return self._localize(ordered)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('question')
    ap.add_argument('--k', type=int, default=6)
    ap.add_argument('--game', default=None)
    ap.add_argument('--compare', action='store_true', help='并排打印 FTS / 向量 / 混合')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    kb = HybridKB()
    if a.compare:
        print(f'问题：{a.question}\n')
        print('=== FTS5（现状）===')
        for i, r in enumerate(kb.fts_rank(a.question, game=a.game, limit=a.k), 1):
            print(f'{i}. [{r["game"]}] {r["eid"]}  bm25={r["fscore"]:.2f}')
            print(f'   {r["text"][:110]}')
        print('\n=== bge-m3 向量 ===')
        for i, r in enumerate(kb.vector_rank(a.question, game=a.game)[:a.k], 1):
            print(f'{i}. [{r["game"]}] {r["eid"]}  cos={r["vscore"]:.3f}')
            print(f'   {r["text"][:110]}')
        print('\n=== 混合（RRF）===')
        for i, r in enumerate(kb.search(a.question, k=a.k, game=a.game), 1):
            print(f'{i}. [{r["game"]}] {r["eid"]}  rrf={r["rrf"]:.4f} '
                  f'fts#{r.get("fts_rank","-")} vec#{r.get("vec_rank","-")}')
            print(f'   {r["text"][:110]}')
        return

    rows = kb.search(a.question, k=a.k, game=a.game)
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        for i, r in enumerate(rows, 1):
            print(f'{i}. [{r["game"]}] {r["eid"]} ({r["lang"]}) rrf={r["rrf"]:.4f}')
            print(f'   {r["text"][:200]}\n')


if __name__ == '__main__':
    main()
