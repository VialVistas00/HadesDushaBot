import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import torch, sentence_transformers
print("VM torch:", torch.__version__, "| cuda:", torch.cuda.is_available())
print("sentence-transformers:", sentence_transformers.__version__)
sys.path.insert(0, r"D:\hades-kb\tools")
from hybrid_search import HybridKB
kb = HybridKB()
m, dev = kb.model
print("device:", dev, "| max_seq_length:", m.max_seq_length)
for q in ("纱线提升多少", "火炬特技吃不吃攻速", "Boss房间为什么不能召唤伴偶"):
    t = time.time(); kb.vector_rank(q); print("  encode+search %4.0f ms  %s" % ((time.time()-t)*1000, q))
