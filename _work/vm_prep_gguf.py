# -*- coding: utf-8 -*-
"""在虚拟机上做 GGUF 转换（不依赖宿主 git clone）。

虚拟机上已有：
  - 模型 D:\models\Qwen2.5-7B-Instruct（15G）
  - llama.cpp exe（winget 装的，含 llama-quantize.exe）
  - python 3.13 + torch(cpu) + transformers
只需要补：gguf 包 + convert 脚本
"""
import os, subprocess, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
PY = r'C:\Users\HPCT\tools\python\python.exe'
WORK = r'D:\models\gguf'
os.makedirs(WORK, exist_ok=True)
LLAMA = r'C:\Users\HPCT\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe'


def sh(cmd, t=600):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=t)
        return ((r.stdout or '') + (r.stderr or '')).strip()
    except Exception as e:
        return 'ERR ' + str(e)


print('=== 1. 虚拟机 transformers 能 import 吗（5.24.1 有已知 bug）===')
print(sh(PY + ' -c "import transformers;print(\'tf\',transformers.__version__)" 2>&1')[:400])

print('\n=== 2. 装 gguf 包 + 转换需要的依赖 ===')
print(sh(PY + ' -m pip install -q gguf numpy sentencepiece protobuf '
             '-i https://mirrors.zju.edu.cn/pypi/web/simple 2>&1', t=600)[-500:])
print(sh(PY + ' -c "import gguf;print(\'gguf\',gguf.__version__)" 2>&1')[:200])

print('\n=== 3. 取 convert 脚本（多源尝试）===')
SCRIPTS = {
    'convert_hf_to_gguf.py': [
        'https://raw.githubusercontent.com/ggml-org/llama.cpp/master/convert_hf_to_gguf.py',
        'https://ghfast.top/https://raw.githubusercontent.com/ggml-org/llama.cpp/master/convert_hf_to_gguf.py',
        'https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@master/convert_hf_to_gguf.py',
    ],
    'convert_lora_to_gguf.py': [
        'https://raw.githubusercontent.com/ggml-org/llama.cpp/master/convert_lora_to_gguf.py',
        'https://ghfast.top/https://raw.githubusercontent.com/ggml-org/llama.cpp/master/convert_lora_to_gguf.py',
        'https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@master/convert_lora_to_gguf.py',
    ],
}
for fn, urls in SCRIPTS.items():
    dst = os.path.join(WORK, fn)
    if os.path.exists(dst) and os.path.getsize(dst) > 5000:
        print('  %s 已存在 %.0f KB' % (fn, os.path.getsize(dst) / 1024))
        continue
    for u in urls:
        try:
            urllib.request.urlretrieve(u, dst)
            print('  %s 下载成功（%.0f KB）来自 %s' % (fn, os.path.getsize(dst) / 1024, u.split('/')[2]))
            break
        except Exception as e:
            print('  %s 失败 %s: %s' % (fn, u.split('/')[2], str(e)[:60]))

print('\n=== 4. llama-quantize 在不在 ===')
print(sh('dir "' + LLAMA + r'\llama-quantize.exe" 2>nul') or '(没有)')
