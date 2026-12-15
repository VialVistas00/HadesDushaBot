# -*- coding: utf-8 -*-
"""
QLoRA 微调（修正版）。

上一个版本有个致命 bug：把 4143 字符的 persona 放进 system，占掉 2578 token，
max_len=1536 时 prompt 就已经截断，labels 全是 -100 —— 训练了 90 分钟什么都没学到。

修正：
  1. 训练样本不带 system persona（实测不带时每条只有 78 token）
     persona 在部署时通过 system prompt 提供，行为由 prompt 控制，改起来也灵活
  2. max_len 降到 512（78 token 的样本用不着 1536）
  3. 构建数据时**强制自检**：有梯度的 label 数必须 > 0，否则立即报错退出
"""
import json, os, sys

os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')

import torch
from datasets import Dataset
from transformers import (AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig,
                          TrainingArguments, Trainer, DataCollatorForSeq2Seq)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

MODEL_ID = os.environ.get('HADES_MODEL', 'Qwen/Qwen2.5-7B-Instruct')
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HADES_DATA', os.path.join(HERE, 'train_clean.jsonl'))
OUT = os.environ.get('HADES_OUT', os.path.join(HERE, 'out', 'hades-lora-v2'))
MAXLEN = int(os.environ.get('HADES_MAXLEN', '512'))
EPOCHS = float(os.environ.get('HADES_EPOCHS', '3'))

print('模型:', MODEL_ID)
print('数据:', DATA)
print('max_len:', MAXLEN, ' epochs:', EPOCHS)

rows = [json.loads(l) for l in open(DATA, encoding='utf-8')]
print('样本:', len(rows))

tok = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token


def build(rec, idx=0):
    msgs = [
        {'role': 'user', 'content': rec['question']},
        {'role': 'assistant', 'content': rec['answer']},
    ]
    full = tok.apply_chat_template(msgs, tokenize=False)
    prompt = tok.apply_chat_template(msgs[:1], tokenize=False, add_generation_prompt=True)
    ids = tok(full, truncation=True, max_length=MAXLEN)['input_ids']
    pids = tok(prompt, truncation=True, max_length=MAXLEN)['input_ids']
    labels = [-100] * len(pids) + ids[len(pids):]
    labels = labels[:len(ids)]
    trained = sum(1 for x in labels if x != -100)
    if trained == 0:
        # 绝不静默：这正是上一版训练空转 90 分钟的原因
        raise RuntimeError(
            '样本 %d 没有任何可训练 label（prompt %d token 已占满 max_len %d）。'
            ' 请检查 persona/问题是否过长。question=%r'
            % (idx, len(pids), MAXLEN, rec['question'][:40]))
    return {'input_ids': ids, 'labels': labels,
            'attention_mask': [1] * len(ids)}


built = [build(r, i) for i, r in enumerate(rows)]
avg_len = sum(len(x['input_ids']) for x in built) / len(built)
avg_trained = sum(sum(1 for y in x['labels'] if y != -100) for x in built) / len(built)
print('平均长度 %.0f token，平均可训练 label %.0f 个' % (avg_len, avg_trained))
ds = Dataset.from_list(built)
print('token 化完成（全部样本自检通过）')

bnb = BitsAndBytesConfig(
    load_in_4bit=True, bnb_4bit_quant_type='nf4',
    bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID, quantization_config=bnb, device_map={'': 0}, trust_remote_code=True)
model = prepare_model_for_kbit_training(model)

lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, bias='none',
                  task_type='CAUSAL_LM',
                  target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj',
                                  'gate_proj', 'up_proj', 'down_proj'])
model = get_peft_model(model, lora)
model.gradient_checkpointing_enable()
model.enable_input_require_grads()
model.print_trainable_parameters()

args = TrainingArguments(
    output_dir=OUT,
    num_train_epochs=EPOCHS,
    per_device_train_batch_size=int(os.environ.get('HADES_BS', '8')),
    gradient_accumulation_steps=int(os.environ.get('HADES_GA', '2')),
    learning_rate=2e-4,
    lr_scheduler_type='cosine',
    warmup_ratio=0.03,
    logging_steps=5,
    save_strategy='epoch',
    save_total_limit=1,
    bf16=True,
    gradient_checkpointing=True,
    report_to='none',
    dataloader_num_workers=4,
    disable_tqdm=False,
)

collator = DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100)
trainer = Trainer(model=model, args=args, train_dataset=ds, data_collator=collator)
trainer.train()
trainer.save_model(OUT)
tok.save_pretrained(OUT)
print('adapter 已保存:', OUT)

# ── 训完立刻验（不带 system，和训练一致）─────────────────────
model.eval()
probes = ['阿里阿德涅的纱线提升多少稀有度', '关羽形态怎么解锁',
          '盾3是哪个形态', '今天天气怎么样']
for q in probes:
    msgs = [{'role': 'user', 'content': q}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors='pt').to('cuda')
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=160, do_sample=False,
                             eos_token_id=tok.eos_token_id)
    ans = tok.decode(out[0][ids['input_ids'].shape[1]:], skip_special_tokens=True)
    print('\n' + '=' * 60)
    print('Q:', q)
    print('A:', ans.strip()[:350])
