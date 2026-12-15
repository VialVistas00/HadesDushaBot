# -*- coding: utf-8 -*-
"""通过虚拟机跳板：在宿主合并 LoRA 到 base，供 Ollama 导入。

Ollama 0.40.2 移除了 ADAPTER 支持，只能先合并成完整权重再导入。
输出到 /tmp（根分区 72G），不占紧张的 /home。
"""
import sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=1800):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


SCRIPT = r'''
import os, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

BASE = "/home/cyp/models/Qwen2.5-7B-Instruct"
ADAPTER = "/home/cyp/hades/train/out/hades-lora-v3"
OUT = "/tmp/hades-merged"

print("加载 tokenizer", flush=True)
tok = AutoTokenizer.from_pretrained(BASE, trust_remote_code=True)

print("加载 base（fp16，CPU）", flush=True)
t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(
    BASE, torch_dtype=torch.float16, device_map="cpu", trust_remote_code=True)
print("  %.1fs" % (time.time() - t0), flush=True)

print("挂 LoRA 并合并", flush=True)
t0 = time.time()
model = PeftModel.from_pretrained(model, ADAPTER)
model = model.merge_and_unload()
print("  %.1fs" % (time.time() - t0), flush=True)

print("保存到", OUT, flush=True)
t0 = time.time()
os.makedirs(OUT, exist_ok=True)
model.save_pretrained(OUT, safe_serialization=True, max_shard_size="4GB")
tok.save_pretrained(OUT)
print("  %.1fs" % (time.time() - t0), flush=True)

total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)
            if os.path.isfile(os.path.join(OUT, f)))
print("DONE %.1f GB" % (total / 2**30), flush=True)
'''

open('/tmp/merge_lora.py', 'w').write(SCRIPT)
print('=== 开始合并（约 5-10 分钟）===')
t0 = time.time()
out = run('cd ~ && source .venv-hades/bin/activate && '
          'python /tmp/merge_lora.py 2>&1 | tail -20', t=1800)
print(out)
print('总耗时 %.1f 分钟' % ((time.time() - t0) / 60))

print('\n=== 结果 ===')
print(run('ls -la /tmp/hades-merged/ 2>/dev/null | head -8'))
print(run('du -sh /tmp/hades-merged 2>/dev/null'))
print(run('df -h / | tail -1'))
c.close()
