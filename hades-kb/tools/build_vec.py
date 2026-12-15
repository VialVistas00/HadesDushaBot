#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
建立语义向量库（bge-m3 + FAISS HNSW）。

用法：
    python tools/build_vec.py                    # 全量重建（zh-CN + en）
    python tools/build_vec.py --langs zh-CN en   # 指定语言
    python tools/build_vec.py --batch 64         # 调节显存

产物（写到 index/）：
    vec.npy        float16 向量矩阵  [N, 1024]
    vec_meta.jsonl 每行一条 {game, id, lang, file, inherit, text}
    vec.hnsw       FAISS HNSW 索引

设计说明：
  · 只收有正文的条目，且只要 zh-CN / en（其余 13 种语言是同一 id 的译文，进库只增加噪声）
  · 文本 = id + inherit + 正文（id 带语义，如 SwordConsecrationTrait 本身就说明是"剑-圣化"）
  · 游戏富文本标记（{...}、$...）先剥掉，否则会污染向量
"""
import argparse, json, os, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB_DIR = HERE.parent
INDEX = KB_DIR / "index"
MODEL_DIR = KB_DIR / "models" / "bge-m3"
ENTRIES = INDEX / "entries.jsonl"

TAG_RE = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')
LANG_DIR = re.compile(r'/(zh-CN|zh-TW|en|ja|ko|de|es|fr|it|pl|pt-BR|ru|tr|uk|el)/')


def clean(s: str) -> str:
    s = TAG_RE.sub(' ', s or '')
    s = s.replace('\\n', ' ').replace('\n', ' ').replace('\t', ' ')
    return re.sub(r'\s{2,}', ' ', s).strip()


def load_docs(langs):
    """流式读 entries.jsonl，返回 (docs, metas)"""
    docs, metas = [], []
    langs = set(langs)
    with open(ENTRIES, encoding='utf-8') as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            text = clean(d.get('text'))
            if len(text) < 2:
                continue
            m = LANG_DIR.search(d.get('file') or '')
            lang = m.group(1) if m else 'other'
            if lang not in langs:
                continue
            eid = d.get('id') or ''
            inherit = d.get('inherit') or ''
            # 拼接：标识符 + 继承 + 正文。标识符本身带语义信号（Sword = 剑，Consecration = 献祭）
            body = f'{eid} | {inherit} | {text}' if inherit else f'{eid} | {text}'
            docs.append(body[:1200])   # 截断到 bge-m3 的有效范围
            metas.append({'game': d['game'], 'id': eid, 'lang': lang,
                          'file': d.get('file'), 'inherit': inherit,
                          'text': text[:800]})
    return docs, metas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--langs', nargs='+', default=['zh-CN', 'en'])
    ap.add_argument('--batch', type=int, default=32)
    ap.add_argument('--maxlen', type=int, default=512)
    ap.add_argument('--out', default=None, help='输出名前缀，默认 vec')
    a = ap.parse_args()

    import numpy as np
    import torch
    from sentence_transformers import SentenceTransformer

    tag = a.out or 'vec'
    t0 = time.time()

    print(f'[1/4] 读取条目（langs={a.langs}）…', flush=True)
    docs, metas = load_docs(a.langs)
    print(f'      {len(docs)} 条，{len({(m["game"], m["id"]) for m in metas})} 个唯一概念，'
          f'{time.time()-t0:.1f}s', flush=True)
    if not docs:
        sys.exit('没有可编码的条目')

    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f'[2/4] 加载模型 {MODEL_DIR.name}（{dev}）…', flush=True)
    model = SentenceTransformer(str(MODEL_DIR), device=dev)
    if dev == 'cuda':
        model.half()
    model.max_seq_length = a.maxlen

    print(f'[3/4] 编码 {len(docs)} 条（batch={a.batch}, maxlen={a.maxlen}）…', flush=True)
    emb = model.encode(docs, batch_size=a.batch, normalize_embeddings=True,
                       show_progress_bar=True, convert_to_numpy=True,
                       device=dev)
    emb = emb.astype('float16')
    print(f'      完成，shape={emb.shape}，{time.time()-t0:.1f}s', flush=True)

    np.save(INDEX / f'{tag}.npy', emb)
    with open(INDEX / f'{tag}_meta.jsonl', 'w', encoding='utf-8') as f:
        for m in metas:
            f.write(json.dumps(m, ensure_ascii=False) + '\n')

    print(f'[4/4] 建 HNSW 索引…', flush=True)
    import faiss
    index = faiss.IndexHNSWFlat(emb.shape[1], 32)
    index.metric_type = faiss.METRIC_INNER_PRODUCT   # 已归一化，内积 = 余弦
    index.add(np.ascontiguousarray(emb.astype('float32')))
    faiss.write_index(index, str(INDEX / f'{tag}.hnsw'))

    total = time.time() - t0
    print(f'\n完成：{INDEX/tag}.npy  {INDEX/tag}.hnsw  {INDEX/tag}_meta.jsonl')
    print(f'总耗时 {total:.1f}s（{len(docs)/total:.0f} 条/秒）')


if __name__ == '__main__':
    main()
