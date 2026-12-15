# -*- coding: utf-8 -*-
"""patch conversion/qwen.py：把 gguf 0.19.0 里不存在的 MODEL_TENSOR.ATTN_QKV_GATE 替换掉。

原因：jsDelivr 拉到的是 llama.cpp master 版脚本，而 pip 上 gguf 最新只到 0.19.0，
枚举里没有 ATTN_QKV_GATE。Qwen2.5 是 dense 模型，不走 MoE 的 QKV gate 分支，
替换成 ATTN_GATE 不影响本模型的转换结果。
"""
import os, re, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WORK = r'D:\models\gguf'
Q = os.path.join(WORK, 'conversion', 'qwen.py')

src = open(Q, encoding='utf-8', errors='replace').read()
before = src.count('ATTN_QKV_GATE')
src2 = src.replace('MODEL_TENSOR.ATTN_QKV_GATE', 'MODEL_TENSOR.ATTN_GATE')
after = src2.count('ATTN_QKV_GATE')

with open(Q, 'w', encoding='utf-8') as f:
    f.write(src2)

print('qwen.py: ATTN_QKV_GATE 出现 %d 次 → 剩 %d 次' % (before, after))

# 其他文件也扫一遍
for fn in os.listdir(os.path.join(WORK, 'conversion')):
    if not fn.endswith('.py'):
        continue
    p = os.path.join(WORK, 'conversion', fn)
    s = open(p, encoding='utf-8', errors='replace').read()
    if 'ATTN_QKV_GATE' in s:
        s2 = s.replace('MODEL_TENSOR.ATTN_QKV_GATE', 'MODEL_TENSOR.ATTN_GATE')
        open(p, 'w', encoding='utf-8').write(s2)
        print('  也 patch 了', fn)

print('\n=== 验证 import ===')
import subprocess
r = subprocess.run([r'C:\Users\HPCT\tools\python\python.exe', '-c',
                    'import sys; sys.path.insert(0, r"D:\\models\\gguf");'
                    'import conversion.qwen; print("qwen OK")'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WORK)
print(((r.stdout or '') + (r.stderr or ''))[-800:])
