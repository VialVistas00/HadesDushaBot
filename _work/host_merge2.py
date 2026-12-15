# -*- coding: utf-8 -*-
"""通过虚拟机跳板：base64 传脚本到宿主并执行 LoRA 合并。"""
import base64, sys, time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import paramiko

SCRIPT = r'''import os, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

BASE = "/home/cyp/models/Qwen2.5-7B-Instruct"
ADAPTER = "/home/cyp/hades/train/out/hades-lora-v3"
OUT = "/tmp/hades-merged"

print("load tokenizer", flush=True)
tok = AutoTokenizer.from_pretrained(BASE, trust_remote_code=True)

print("load base fp16 cpu", flush=True)
t0 = time.time()
model = AutoModelForCausalLM.from_pretrained(
    BASE, torch_dtype=torch.float16, device_map="cpu", trust_remote_code=True)
print("  %.1fs" % (time.time() - t0), flush=True)

print("attach + merge lora", flush=True)
t0 = time.time()
model = PeftModel.from_pretrained(model, ADAPTER)
model = model.merge_and_unload()
print("  %.1fs" % (time.time() - t0), flush=True)

print("save", OUT, flush=True)
t0 = time.time()
os.makedirs(OUT, exist_ok=True)
model.save_pretrained(OUT, safe_serialization=True, max_shard_size="4GB")
tok.save_pretrained(OUT)
print("  %.1fs" % (time.time() - t0), flush=True)

total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)
            if os.path.isfile(os.path.join(OUT, f)))
print("DONE %.1f GB" % (total / 2**30), flush=True)
'''

b64 = base64.b64encode(SCRIPT.encode('utf-8')).decode('ascii')

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect('192.168.122.1', port=9446, username='cyp', password='xxxx8XXXX',
          timeout=20, allow_agent=False, look_for_keys=False)


def run(cmd, t=1800):
    _, o, e = c.exec_command(cmd, timeout=t)
    return (o.read().decode('utf-8', 'replace') + e.read().decode('utf-8', 'replace')).strip()


print('=== 传脚本（base64）===')
print(run("echo '%s' | base64 -d > /tmp/merge_lora.py && wc -l /tmp/merge_lora.py" % b64, t=60))

print('\n=== 开始合并 ===')
t0 = time.time()
out = run('cd ~ && source .venv-hades/bin/activate && python /tmp/merge_lora.py 2>&1 | tail -18', t=1800)
print(out)
print('总耗时 %.1f 分钟' % ((time.time() - t0) / 60))

print('\n=== 结果 ===')
print(run('ls -la /tmp/hades-merged/ 2>/dev/null | head -8', t=60))
print(run('du -sh /tmp/hades-merged 2>/dev/null', t=60))
print(run('df -h / | tail -1', t=60))
c.close()
