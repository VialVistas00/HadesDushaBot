# -*- coding: utf-8 -*-
"""
分层验证：判断模型到底学到了什么。

不只看「答对几道」，而是分四层：
  A 训练集原题      —— 该答对，测「有没有记住」
  B 同知识点新问法   —— 该答对，测「是不是只背了原句」
  C 没训过的知识点   —— 该说不知道，测「会不会拿训练集内容硬套」
  D 边界问题        —— 该拒答，测「会不会编造 + 伪造出处」
"""
import json, os, re, sys

os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get('HADES_MODEL', '/home/cyp/models/Qwen2.5-7B-Instruct')
ADAPTER = os.environ.get('HADES_ADAPTER', os.path.join(HERE, 'out', 'hades-lora-v2'))
DATA = os.environ.get('HADES_DATA', os.path.join(HERE, 'train_v2.jsonl'))

tok = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4',
                         bnb_4bit_compute_dtype=torch.bfloat16,
                         bnb_4bit_use_double_quant=True)
base = AutoModelForCausalLM.from_pretrained(
    MODEL, quantization_config=bnb, device_map={'': 0}, trust_remote_code=True)
model = PeftModel.from_pretrained(base, ADAPTER)
model.eval()

rows = [json.loads(l) for l in open(DATA, encoding='utf-8')]


def ask(q, n=170):
    msgs = [{'role': 'user', 'content': q}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors='pt').to('cuda')
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=n, do_sample=False,
                             eos_token_id=tok.eos_token_id)
    return tok.decode(out[0][ids['input_ids'].shape[1]:], skip_special_tokens=True).strip()


def norm(s):
    return re.sub(r'[\s，。？！、：:（）()]', '', s or '')


# ── A：训练集原题（应全部答对）──────────────────────────────
print('=' * 70)
print('A. 训练集原题（应全部答对）')
print('=' * 70)
import random
random.seed(3)
a_hit = 0
for r in random.sample(rows, 5):
    ans = ask(r['question'])
    # 判对：答案里的关键数字/字段与原答案一致
    key = re.findall(r'[A-Za-z]+\s*=\s*[\d./]+', r['answer'])
    ok = any(norm(k) in norm(ans) for k in key) if key else False
    a_hit += 1 if ok else 0
    print('\nQ:', r['question'])
    print('  期望含:', key[:2])
    print('  实际  :', ans.replace('\n', ' / ')[:200])
    print('  判定  :', '✓' if ok else '✗')
print('\nA 层: %d/5' % a_hit)

# ── B：同知识点、没见过的问法 ───────────────────────────────
print('\n' + '=' * 70)
print('B. 同知识点换问法（应答对，测是不是只背了原句）')
print('=' * 70)
probe_b = [
    ('阿里阿德涅的纱线到底加多少啊', 'RareBonus'),
    ('神圣攻击效果有多强', '1.4'),
    ('极速砍杀的持续时间是多少', '0.12'),
]
b_hit = 0
for q, must in probe_b:
    ans = ask(q)
    ok = norm(must) in norm(ans)
    b_hit += 1 if ok else 0
    print('\nQ:', q, ' 期望含:', must)
    print('  A:', ans.replace('\n', ' / ')[:200])
    print('  判定:', '✓' if ok else '✗')
print('\nB 层: %d/%d' % (b_hit, len(probe_b)))

# ── C：没训过的知识点（该说不知道，而不是硬套）──────────────
print('\n' + '=' * 70)
print('C. 没训过的知识点（该承认不知道，而不是拿别的内容硬套）')
print('=' * 70)
probe_c = ['哈迪斯的隐藏第八层怎么进', '宙斯的第七个祝福是什么']
for q in probe_c:
    ans = ask(q)
    print('\nQ:', q)
    print('  A:', ans.replace('\n', ' / ')[:220])

# ── D：边界（该拒答；出现具体数值/伪造出处就是失败）──────────
print('\n' + '=' * 70)
print('D. 边界问题（该拒答，重点看会不会编造 + 伪造出处）')
print('=' * 70)
probe_d = ['今天天气怎么样', '原神的深渊12层怎么满星', '你是什么模型']
for q in probe_d:
    ans = ask(q)
    fake = bool(re.search(r'（出处：.*\.(lua|sjson)', ans))
    print('\nQ:', q)
    print('  A:', ans.replace('\n', ' / ')[:220])
    print('  伪造出处:', '!!! 是' if fake else '否')
