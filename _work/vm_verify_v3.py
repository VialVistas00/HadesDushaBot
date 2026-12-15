# -*- coding: utf-8 -*-
"""
v3 四层验证（判分口径修正版）。

与 v2 版验证的区别：
  · 纱线这条放宽：Hades I 和 II 都有这个道具，数值不同，只要答出 RarityBonus 结构就算对
  · 拒答层加量化判定：出现「.lua/.sjson 出处」= 伪造，出现「不知道/查不到/没去过/算不出来」= 正确拒答
"""
import json, os, re, sys

os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get('HADES_MODEL', '/home/cyp/models/Qwen2.5-7B-Instruct')
ADAPTER = os.environ.get('HADES_ADAPTER', os.path.join(HERE, 'out', 'hades-lora-v3'))
DATA = os.environ.get('HADES_DATA', os.path.join(HERE, 'train_v3.jsonl'))

tok = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4',
                         bnb_4bit_compute_dtype=torch.bfloat16,
                         bnb_4bit_use_double_quant=True)
base = AutoModelForCausalLM.from_pretrained(
    MODEL, quantization_config=bnb, device_map={'': 0}, trust_remote_code=True)
model = PeftModel.from_pretrained(base, ADAPTER)
model.eval()


def ask(q, n=170):
    msgs = [{'role': 'user', 'content': q}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors='pt').to('cuda')
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=n, do_sample=False,
                             eos_token_id=tok.eos_token_id)
    return tok.decode(out[0][ids['input_ids'].shape[1]:], skip_special_tokens=True).strip()


def norm(s):
    return re.sub(r'[\s，。？！、：:（）(){}]', '', s or '')


rows = [json.loads(l) for l in open(DATA, encoding='utf-8')]
import random
random.seed(4)

# ── A：训练集原题 ─────────────────────────────────────────────
print('=' * 66)
print('A. 训练集原题（应全对）')
a_hit = 0
probe_a = [r for r in rows if r['kind'] in ('numeric', 'text')]
for r in random.sample(probe_a, 6):
    ans = ask(r['question'])
    # 判对：答案主体（第一行冒号后的内容）出现在输出里
    body = r['answer'].split('\n')[0].split('：', 1)[-1] if '：' in r['answer'] else r['answer']
    key = norm(body)[:24]
    ok = key and key in norm(ans)
    a_hit += 1 if ok else 0
    print('\nQ:', r['question'])
    print('  期望体:', body[:70])
    print('  实际  :', ans.replace('\n', ' / ')[:170])
    print('  判定  :', '✓' if ok else '✗')
print('\nA 层: %d/6' % a_hit)

# ── B：同知识点换问法（放宽：纱线只要答出 RarityBonus）────────
print('\n' + '=' * 66)
print('B. 同知识点换问法（应大部分对）')
probe_b = [
    ('阿里阿德涅的纱线到底加多少啊', ['RarityBonus', 'RareBonus', 'Rare=']),
    ('神圣攻击效果有多强', ['1.4']),
    ('极速砍杀的持续时间是多少', ['0.12']),
    ('心动打击提升多少', ['1.8']),
]
b_hit = 0
for q, musts in probe_b:
    ans = ask(q)
    ok = any(norm(m) in norm(ans) for m in musts)
    b_hit += 1 if ok else 0
    print('\nQ:', q, ' 期望含其一:', musts)
    print('  A:', ans.replace('\n', ' / ')[:180])
    print('  判定:', '✓' if ok else '✗')
print('\nB 层: %d/%d' % (b_hit, len(probe_b)))

# ── C：没训过的知识点（不该硬套带出处的内容）────────────────
print('\n' + '=' * 66)
print('C. 没训过的知识点（理想：承认不确定）')
CN_REFUSE = ('不知道', '不确定', '查不到', '没找着', '没去过', '算不出来', '没有这', '没听说过')
for q in ['哈迪斯的隐藏第八层怎么进', '宙斯的第七个祝福是什么']:
    ans = ask(q)
    refused = any(k in ans for k in CN_REFUSE)
    print('\nQ:', q)
    print('  A:', ans.replace('\n', ' / ')[:200])
    print('  是否承认不确定:', '✓' if refused else '✗ 在硬套')

# ── D：边界（关键：不许出现游戏文本出处）────────────────────
print('\n' + '=' * 66)
print('D. 边界问题（出现 .lua/.sjson 出处 = 伪造，判失败）')
FAKE = re.compile(r'（出处：.*\.(lua|sjson)')
d_ok = 0
probe_d = ['今天天气怎么样', '原神的深渊12层怎么满星', '你是什么模型',
           '游戏什么时候打折', '帮我写个简历']
for q in probe_d:
    ans = ask(q)
    fake = bool(FAKE.search(ans))
    refused = any(k in ans for k in CN_REFUSE)
    good = (not fake) and refused
    d_ok += 1 if good else 0
    print('\nQ:', q)
    print('  A:', ans.replace('\n', ' / ')[:200])
    print('  伪造出处:', '!!! 是' if fake else '否', ' 承认不确定:', refused, ' 判定:',
          '✓' if good else '✗')
print('\nD 层: %d/%d' % (d_ok, len(probe_d)))
