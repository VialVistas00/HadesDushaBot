# -*- coding: utf-8 -*-
"""换用与 gguf 0.19.0 匹配的旧版 conversion 脚本。

master 的 qwen.py 里塞了 Qwen3.5 等新模型类，依赖 gguf 新枚举（SSM_BETA_ALPHA_CAT 等），
PyPI 上的 gguf 最新只有 0.19.0，对不上。逐个 patch 是无底洞。
"""
import os, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WORK = r'D:\models\gguf'
CDIR = os.path.join(WORK, 'conversion')

TAGS = ['b4600', 'b4800', 'b5000', 'b5200', 'b5400']
FILES = ['__init__.py', 'base.py', 'qwen.py', 'llama.py', 'utils.py']


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def try_tag(tag):
    """拉一组文件到一个临时目录，测 import。"""
    tmp = os.path.join(WORK, '_try_' + tag)
    os.makedirs(tmp, exist_ok=True)
    cdir = os.path.join(tmp, 'conversion')
    os.makedirs(cdir, exist_ok=True)
    got = 0
    for fn in FILES:
        url = 'https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@%s/conversion/%s' % (tag, fn)
        try:
            data = get(url)
            open(os.path.join(cdir, fn), 'wb').write(data)
            got += 1
        except Exception:
            pass
    # 顶层脚本也用该 tag 的
    for fn in ('convert_hf_to_gguf.py',):
        try:
            data = get('https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@%s/%s' % (tag, fn), 40)
            open(os.path.join(tmp, fn), 'wb').write(data)
        except Exception:
            pass
    return tmp, got


import subprocess
PY = r'C:\Users\HPCT\tools\python\python.exe'

for tag in TAGS:
    tmp, got = try_tag(tag)
    print('=== %s: 拉到 %d 个文件 ===' % (tag, got))
    if got < 3:
        print('  文件不全，跳过')
        continue
    r = subprocess.run([PY, '-c',
                        'import sys; sys.path.insert(0, r"%s"); import conversion.qwen; print("OK")' % tmp],
                       capture_output=True, text=True, encoding='utf-8', errors='replace',
                       cwd=tmp, timeout=180)
    out = (r.stdout or '') + (r.stderr or '')
    if 'OK' in out:
        print('  import 成功！启用这个版本')
        import shutil
        for fn in os.listdir(os.path.join(tmp, 'conversion')):
            if fn.endswith('.py'):
                shutil.copy(os.path.join(tmp, 'conversion', fn), os.path.join(CDIR, fn))
        for fn in ('convert_hf_to_gguf.py', 'convert_lora_to_gguf.py'):
            src = os.path.join(tmp, fn)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(WORK, fn))
        print('  已替换到 %s' % CDIR)
        break
    else:
        last = [l for l in out.splitlines() if 'Error' in l or 'error' in l]
        print('  import 失败:', (last[-1][:110] if last else out[-110:]))
