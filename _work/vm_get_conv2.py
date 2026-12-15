# -*- coding: utf-8 -*-
"""虚拟机侧：用 jsDelivr API 列 llama.cpp 的 conversion 目录，逐个下载 .py。"""
import json, os, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WORK = r'D:\models\gguf'
CDIR = os.path.join(WORK, 'conversion')
os.makedirs(CDIR, exist_ok=True)


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


print('=== jsDelivr 目录 API ===')
files = []
for api in ('https://data.jsdelivr.com/v1/packages/gh/ggml-org/llama.cpp@master?structure=flat',
            'https://data.jsdelivr.com/v1/package/gh/ggml-org/llama.cpp@master/flat'):
    try:
        data = json.loads(get(api, 40).decode())
        allfiles = data.get('files', [])
        files = [f['name'] for f in allfiles
                 if f['name'].startswith('/conversion/') and f['name'].endswith('.py')]
        print('  API 可用：找到 %d 个 conversion/*.py' % len(files))
        break
    except Exception as e:
        print('  %s 失败: %s' % (api.split('/')[2], str(e)[:60]))

if not files:
    # 兜底：猜常用文件名
    print('  API 不行，用已知文件名兜底')
    files = ['/conversion/' + n for n in (
        '__init__.py', 'base.py', 'qwen.py', 'llama.py', 'utils.py')]

ok = 0
for f in files:
    name = os.path.basename(f)
    dst = os.path.join(CDIR, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        ok += 1
        continue
    url = 'https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@master' + f
    try:
        data = get(url, 30)
        with open(dst, 'wb') as fh:
            fh.write(data)
        ok += 1
    except Exception as e:
        print('  %s 失败 %s' % (name, type(e).__name__))

print('\n=== 结果：conversion 包 %d 个文件 ===' % ok)
print('  ' + ', '.join(sorted(os.listdir(CDIR))[:20]))

# 顶层脚本也重新拉一次（确保是配套版本）
for f in ('convert_hf_to_gguf.py', 'convert_lora_to_gguf.py'):
    try:
        data = get('https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@master/' + f, 40)
        with open(os.path.join(WORK, f), 'wb') as fh:
            fh.write(data)
        print('  %s 已更新 %.0f KB' % (f, len(data) / 1024))
    except Exception as e:
        print('  %s 失败 %s' % (f, type(e).__name__))
