# -*- coding: utf-8 -*-
"""在 Windows 虚拟机上下载宿主暴露的模型文件（内网直传）。"""
import os, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE = 'http://192.168.122.1:8899/Qwen2.5-7B-Instruct'
DEST = r'D:\models\Qwen2.5-7B-Instruct'
os.makedirs(DEST, exist_ok=True)

FILES = [
    'config.json', 'generation_config.json', 'model.safetensors.index.json',
    'tokenizer.json', 'tokenizer_config.json', 'vocab.json', 'merges.txt',
    'model-00001-of-00004.safetensors', 'model-00002-of-00004.safetensors',
    'model-00003-of-00004.safetensors', 'model-00004-of-00004.safetensors',
]

# ── 先测速：拉第一个大文件的前 200MB ──────────────────────────
print('=== 内网测速（取 model-00001 前 200MB）===')
url = BASE + '/model-00001-of-00004.safetensors'
req = urllib.request.Request(url)
req.add_header('Range', 'bytes=0-209715199')
t = time.time()
n = 0
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        while n < 209715200:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            n += len(chunk)
except Exception as e:
    print('测速中断:', type(e).__name__, e)
dt = time.time() - t
sp = n / 1048576 / dt if dt > 0 else 0
print('  %.0f MB / %.1f s = %.1f MB/s' % (n / 1048576, dt, sp))
if sp > 0:
    print('  15GB 预计 %.0f 分钟' % (15000 / sp / 60))

if sp < 5:
    print('\n内网速度偏低，仍继续（总比绕外网强）')

# ── 正式下载 ────────────────────────────────────────────────
print('\n=== 开始下载 ===')
total_t = time.time()
for i, fn in enumerate(FILES, 1):
    dst = os.path.join(DEST, fn)
    if os.path.exists(dst):
        print('  [%d/%d] %-40s 已存在，跳过' % (i, len(FILES), fn))
        continue
    t0 = time.time()
    try:
        urllib.request.urlretrieve(BASE + '/' + fn, dst + '.part')
        os.replace(dst + '.part', dst)
        sz = os.path.getsize(dst) / 1048576
        print('  [%d/%d] %-40s %8.0f MB  %5.1fs  %5.1f MB/s'
              % (i, len(FILES), fn, sz, time.time() - t0, sz / max(0.01, time.time() - t0)))
    except Exception as e:
        print('  [%d/%d] %-40s 失败: %s' % (i, len(FILES), fn, e))

total = sum(os.path.getsize(os.path.join(DEST, f)) for f in os.listdir(DEST)
            if os.path.isfile(os.path.join(DEST, f)))
print('\n完成：%s  共 %.1f GB  耗时 %.1f 分钟'
      % (DEST, total / 2**30, (time.time() - total_t) / 60))
