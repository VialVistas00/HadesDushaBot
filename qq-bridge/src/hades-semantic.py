"""Offline BGE prototype classifier. Only numeric results leave this process."""
import sys, json, os
os.environ.update(HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false", HF_HUB_DISABLE_PROGRESS_BARS="1")
import torch
from transformers import AutoTokenizer, AutoModel

torch.set_num_threads(2)
tokenizer = AutoTokenizer.from_pretrained(sys.argv[1], local_files_only=True)
model = AutoModel.from_pretrained(sys.argv[1], local_files_only=True).eval()

@torch.inference_mode()
def encode(texts):
    tokens = tokenizer(texts, padding=True, truncation=True, max_length=96, return_tensors="pt")
    return torch.nn.functional.normalize(model(**tokens).last_hidden_state[:, 0], dim=1)

examples = {
    "support": ["这个搭配非常好用，推荐大家试试", "打起来特别舒服，伤害很高", "这个流派很稳，清怪效率高", "我每次都用这套，轻松通关", "这套真香，强得离谱"],
    "oppose": ["不推荐这个搭配，太难用了", "打起来很吃力，输出不够", "这套启动太慢，清怪效率低", "我试了很多次都打不过，太刮痧了", "这个流派很弱，容易暴毙"],
    "question": ["这个流派怎么样，有人用过吗", "该选什么祝福，怎么玩", "这套能打高热吗", "哪个武器好用", "求推荐一个搭配"],
    "other": ["我去吃饭了", "哈哈哈哈，开玩笑的", "今天晚上有人上线吗", "这是个游戏里的物品", "之前看到有人玩这个"]
}
centers = torch.nn.functional.normalize(encode(sum(examples.values(), [])).reshape(len(examples),5,-1).mean(1),dim=1)
print('{"ready":true}',flush=True)
for line in sys.stdin:
    try:
        req=json.loads(line)
        vectors=encode(req["texts"])
        result=[]
        for row in (vectors @ centers.T):
            scores, ids=row.topk(2)
            result.append([list(examples)[ids[0].item()],round(scores[0].item(),4),round((scores[0]-scores[1]).item(),4)])
        print(json.dumps({"labels":result}),flush=True)
    except Exception:
        print('{"error":true}',flush=True)
