# -*- coding: utf-8 -*-
"""虚拟机侧：拉 adapter + 体检推理环境。"""
import os, subprocess, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
PY = r'C:\Users\HPCT\tools\python\python.exe'


def sh(cmd, t=180):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=t)
        return ((r.stdout or '') + (r.stderr or '')).strip()
    except Exception as e:
        return 'ERR ' + str(e)


print('=== 1. 拉 adapter（走内网 HTTP）===')
BASE = 'http://192.168.122.1:8899/hades-lora-v3'
DEST = r'D:\models\hades-lora-v3'
os.makedirs(DEST, exist_ok=True)
for fn in ('adapter_config.json', 'adapter_model.safetensors',
           'tokenizer.json', 'tokenizer_config.json', 'vocab.json',
           'merges.txt', 'special_tokens_map.json', 'added_tokens.json'):
    dst = os.path.join(DEST, fn)
    if os.path.exists(dst):
        print('  %-36s 已存在' % fn)
        continue
    try:
        t0 = time.time()
        urllib.request.urlretrieve(BASE + '/' + fn, dst + '.part')
        os.replace(dst + '.part', dst)
        print('  %-36s %7.1f MB  %.2fs' % (fn, os.path.getsize(dst) / 1048576, time.time() - t0))
    except Exception as e:
        print('  %-36s 失败: %s' % (fn, e))

print('\n=== 2. 推理环境体检 ===')
print('python:', sh(PY + ' -V'))
print(sh(PY + ' -c "'
         'import torch, transformers, sys;'
         'print(\'torch\', torch.__version__, \'cuda\', torch.cuda.is_available());'
         'print(\'device\', torch.cuda.get_device_name(0) if torch.cuda.is_available() else \'-\');'
         'print(\'vram GB\', round(torch.cuda.get_device_properties(0).total_memory/2**30,1) if torch.cuda.is_available() else 0);'
         'print(\'transformers\', transformers.__version__)"'))
print(sh(PY + ' -c "import importlib.util as u; [print(m, \'OK\' if u.find_spec(m) else \'MISSING\') for m in (\'peft\',\'accelerate\',\'bitsandbytes\')]"'))
