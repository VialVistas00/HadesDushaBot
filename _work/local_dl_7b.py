# -*- coding: utf-8 -*-
"""本机下载 Qwen2.5-7B-Instruct（走 hf-mirror），断点续传。"""
import os, sys, time

os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0'

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from huggingface_hub import snapshot_download

DEST = r'D:\models\Qwen2.5-7B-Instruct'
os.makedirs(os.path.dirname(DEST), exist_ok=True)

t = time.time()
p = snapshot_download(
    'Qwen/Qwen2.5-7B-Instruct',
    local_dir=DEST,
    allow_patterns=['*.json', '*.safetensors', '*.model', 'tokenizer*', 'vocab*', 'merges*'],
    max_workers=4,
)
print('DONE', p, int(time.time() - t), 's')
total = sum(os.path.getsize(os.path.join(DEST, f))
            for f in os.listdir(DEST)
            if os.path.isfile(os.path.join(DEST, f)))
print('总大小 %.1f GB' % (total / 2**30))
