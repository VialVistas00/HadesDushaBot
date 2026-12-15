# -*- coding: utf-8 -*-
"""VM 侧混合检索验收：模型能否加载、检索是否走向量、延迟多少。"""
import os, sys, time

KB = r'D:\hades-kb'
sys.path.insert(0, KB)
os.environ.setdefault('PYTHONIOENCODING', 'utf-8')

print('--- 依赖 ---')
for m in ('numpy', 'faiss', 'torch', 'sentence_transformers'):
    try:
        mod = __import__(m)
        print(' ', m, getattr(mod, '__version__', '?'))
    except Exception as e:
        print(' ', m, 'FAIL', e)

import torch
print('  cuda:', torch.cuda.is_available())

print('\n--- 加载 ---')
t = time.time()
import kb as kbmod
k = kbmod.KB()
print(f'  KB {time.time()-t:.1f}s')

t = time.time()
hb = kbmod._hybrid_backend()
print(f'  混合检索 {time.time()-t:.1f}s  {kbmod.hybrid_status()}')

if not hb:
    sys.exit('混合检索没起来，检查 index/vec.hnsw 与 models/bge-m3')

print('\n--- 检索 ---')
qs = ['Boss房间 伴偶 不能召唤 禁用', '杖1特攻打特效还是物理', '双重祝福', '银颅特殊怎么用']
for q in qs:
    t = time.time()
    r = k._retrieve(q, limit=3)
    dt = (time.time() - t) * 1000
    print(f'  [{dt:5.0f} ms] {q}')
    for s in r[:3]:
        print(f'      {s["game"]} {s["eid"]}  fts#{s.get("fts_rank")} vec#{s.get("vec_rank")}')

print('\n--- 端到端 answer() ---')
t = time.time()
a = k.answer('盾3特攻的伤害是多少', limit=4)
print(f'  {time.time()-t:.2f}s  sources={len(a["sources"])}')
print('  citations:', a['citations'][:3])

print('\nOK')
