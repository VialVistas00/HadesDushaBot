# -*- coding: utf-8 -*-
"""在服务器上验证：训练样本的 labels 是不是全 -100（那样等于没训）。"""
import json
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained("/home/cyp/models/Qwen2.5-7B-Instruct")
persona = open("/home/cyp/hades/train/persona.txt", encoding="utf-8").read().strip()
rec = json.loads(open("/home/cyp/hades/train/train_clean.jsonl", encoding="utf-8").readline())

msgs = [{"role": "system", "content": persona},
        {"role": "user", "content": rec["question"]},
        {"role": "assistant", "content": rec["answer"]}]
full = tok.apply_chat_template(msgs, tokenize=False)
prompt = tok.apply_chat_template(msgs[:2], tokenize=False, add_generation_prompt=True)

MAX = 1536
ids = tok(full, truncation=True, max_length=MAX)["input_ids"]
pids = tok(prompt, truncation=True, max_length=MAX)["input_ids"]
labels = [-100] * len(pids) + ids[len(pids):]

print("persona 字符      :", len(persona))
print("prompt token 全文 :", len(tok(prompt)["input_ids"]))
print("full   token 全文 :", len(tok(full)["input_ids"]))
print("截断后 ids / pids :", len(ids), "/", len(pids))
print("labels 长度       :", len(labels))
trained = sum(1 for x in labels if x != -100)
print("有梯度 label 数   :", trained, "   <<< 0 表示训练完全空转")

# 换算：如果去掉 persona 会怎样
msgs2 = msgs[1:]
full2 = tok.apply_chat_template(msgs2, tokenize=False)
print("\n[对照] 不带 persona 的样本长度:", len(tok(full2)["input_ids"]), "token")
if trained == 0:
    print("\n!!! 确认 bug：labels 全 -100，刚才那次训练等于白跑")
