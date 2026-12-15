# -*- coding: utf-8 -*-
"""诊断：模型参数在哪个设备、prefill 和 decode 各占多少时间。"""
import os, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.129', port=22, username='HPCT',
          key_filename=os.path.expanduser('~/.ssh/hades_kb_ed25519'),
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=600):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


DIAG = r'''# -*- coding: utf-8 -*-
import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

BASE = r"D:\models\Qwen2.5-7B-Instruct"
ADAPTER = r"D:\models\hades-lora-v3"

tok = AutoTokenizer.from_pretrained(BASE, trust_remote_code=True)
t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(
    BASE, torch_dtype=torch.bfloat16, device_map={"": 0},
    trust_remote_code=True, low_cpu_mem_usage=True,
    attn_implementation="sdpa")
model = PeftModel.from_pretrained(model, ADAPTER)
model.eval()
print("加载 %.1fs" % (time.time() - t0))

# 参数设备分布
devs = {}
for n, p in model.named_parameters():
    d = str(p.device)
    devs[d] = devs.get(d, 0) + p.numel()
print("参数设备分布:", {k: "%.2fB" % (v / 1e9) for k, v in devs.items()})
print("attn impl:", getattr(model.config, "_attn_implementation", "?"))

# 分阶段计时
msgs = [{"role": "system", "content": "你是杜莎。"},
        {"role": "user", "content": "神圣攻击的加成是多少"}]
text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
ids = tok(text, return_tensors="pt").to("cuda")
print("prompt tokens:", ids["input_ids"].shape[1])

for n_new in (10, 50, 100):
    torch.cuda.synchronize()
    t0 = time.time()
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=n_new, do_sample=False,
                             pad_token_id=tok.eos_token_id, use_cache=True)
    torch.cuda.synchronize()
    dt = time.time() - t0
    print("max_new=%3d -> %.2fs  (%.1f tok/s)" % (n_new, dt, n_new / dt))
'''
sftp = c.open_sftp()
with sftp.open('D:/models/diag_speed.py', 'w') as f:
    f.write(DIAG.encode('utf-8'))
sftp.close()

print('=== 诊断（前 30 秒是加载）===')
out = run('D:\\venvs\\hades-infer\\Scripts\\python.exe D:\\models\\diag_speed.py 2>&1', t=600)
for l in out.splitlines():
    if any(k in l for k in ('加载', '参数设备', 'attn', 'prompt', 'max_new', 'Error', 'error')):
        print(' ', l[:200])
c.close()
