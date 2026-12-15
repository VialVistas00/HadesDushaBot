# -*- coding: utf-8 -*-
"""虚拟机侧：装 peft，用 transformers 直接加载 v3，测实际推理速度。

虚拟机 torch 是 CPU 版，但有 128 核 / 128G 内存。先测出真实速度再决定要不要死磕 GPU。
"""
import os, subprocess, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
PY = r'C:\Users\HPCT\tools\python\python.exe'


def sh(cmd, t=900):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=t)
        return ((r.stdout or '') + (r.stderr or '')).strip()
    except Exception as e:
        return 'ERR ' + str(e)


print('=== 1. 装 peft（浙大镜像）===')
print(sh(PY + ' -m pip install -q peft accelerate -i https://mirrors.zju.edu.cn/pypi/web/simple 2>&1', t=600)[-400:])
print(sh(PY + ' -c "import peft;print(\'peft\',peft.__version__)" 2>&1')[:200])

print('\n=== 2. 尝试加载模型（CPU，fp16）+ 计时一条推理 ===')
TEST = r'''# -*- coding: utf-8 -*-
import os, sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

BASE = r"D:\models\Qwen2.5-7B-Instruct"
ADAPTER = r"D:\models\hades-lora-v3"

print("tokenizer", flush=True)
tok = AutoTokenizer.from_pretrained(BASE, trust_remote_code=True)

print("model fp32 cpu (fp16 on cpu is slow)", flush=True)
t0 = time.time()
try:
    model = AutoModelForCausalLM.from_pretrained(
        BASE, torch_dtype=torch.bfloat16, device_map="cpu",
        trust_remote_code=True, low_cpu_mem_usage=True)
except Exception as e:
    print("bf16 失败，退 fp32:", e, flush=True)
    model = AutoModelForCausalLM.from_pretrained(
        BASE, torch_dtype=torch.float32, device_map="cpu",
        trust_remote_code=True, low_cpu_mem_usage=True)
print("  load %.1fs" % (time.time() - t0), flush=True)

print("lora", flush=True)
model = PeftModel.from_pretrained(model, ADAPTER)
model.eval()

torch.set_num_threads(64)

for q in ["阿里阿德涅的纱线提升多少稀有度", "关羽形态怎么解锁", "今天天气怎么样"]:
    msgs = [{"role": "user", "content": q}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    ids = tok(text, return_tensors="pt")
    t0 = time.time()
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=80, do_sample=False,
                             pad_token_id=tok.eos_token_id)
    dt = time.time() - t0
    n = out.shape[1] - ids["input_ids"].shape[1]
    ans = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
    print("\nQ: %s" % q, flush=True)
    print("A: %s" % ans.strip()[:200], flush=True)
    print("  %.1fs, %d tokens, %.2f tok/s" % (dt, n, n / dt if dt else 0), flush=True)
'''
with open(r'D:\models\test_infer.py', 'w', encoding='utf-8') as f:
    f.write(TEST)

print(sh(PY + r' D:\models\test_infer.py 2>&1', t=1800)[-2500:])
