# -*- coding: utf-8 -*-
"""虚拟机侧：下载 llama.cpp 源码（取 conversion 包），多个源试速度。"""
import os, sys, time, urllib.request, zipfile

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WORK = r'D:\models\gguf'
os.makedirs(WORK, exist_ok=True)
ZIP = os.path.join(WORK, 'llama-src.zip')

SOURCES = [
    ('jsdelivr', 'https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@master/conversion/base.py'),
    ('ghfast', 'https://ghfast.top/https://raw.githubusercontent.com/ggml-org/llama.cpp/master/conversion/base.py'),
    ('raw', 'https://raw.githubusercontent.com/ggml-org/llama.cpp/master/conversion/base.py'),
]

print('=== 先确认 conversion 包能否访问 ===')
ok_src = None
for name, u in SOURCES:
    try:
        t = time.time()
        with urllib.request.urlopen(u, timeout=20) as r:
            n = len(r.read())
        print('  %-10s 200, %d bytes, %.1fs' % (name, n, time.time() - t))
        if not ok_src:
            ok_src = name
    except Exception as e:
        print('  %-10s 失败 %s' % (name, type(e).__name__))

if not ok_src:
    print('全部失败')
    sys.exit(1)

print('\n=== 下载源码 zip（只需 conversion/ 目录，但整包最省事）===')
ZIPS = [
    'https://ghfast.top/https://github.com/ggml-org/llama.cpp/archive/refs/heads/master.zip',
    'https://github.com/ggml-org/llama.cpp/archive/refs/heads/master.zip',
    'https://cdn.jsdelivr.net/gh/ggml-org/llama.cpp@master/../../..//llama.cpp.zip',
]
done = False
for u in ZIPS:
    try:
        print('  试 %s' % u.split('/')[2])
        t = time.time()
        urllib.request.urlretrieve(u, ZIP)
        sz = os.path.getsize(ZIP) / 1048576
        print('  成功 %.1f MB, %.1fs (%.1f MB/s)' % (sz, time.time() - t, sz / max(0.1, time.time() - t)))
        done = True
        break
    except Exception as e:
        print('  失败 %s: %s' % (type(e).__name__, str(e)[:70]))

if done:
    print('\n=== 解压 ===')
    with zipfile.ZipFile(ZIP) as z:
        names = [n for n in z.namelist() if '/conversion/' in n]
        print('  包内 conversion 文件数:', len(names))
        for n in names:
            z.extract(n, WORK)
    # 找到解压出来的根目录
    for d in os.listdir(WORK):
        full = os.path.join(WORK, d)
        if os.path.isdir(full) and os.path.isdir(os.path.join(full, 'conversion')):
            print('  源码根目录:', full)
            # 把顶层需要的脚本也拷过来
            for f in ('convert_hf_to_gguf.py', 'convert_lora_to_gguf.py'):
                src = os.path.join(full, f)
                if os.path.exists(src):
                    import shutil
                    shutil.copy(src, os.path.join(WORK, f))
                    print('  已更新', f)
            break
else:
    print('zip 下载全部失败，改为逐文件拉 conversion 包')
    # 兜底：从 GitHub API 列目录逐个下载
    import json
    api = 'https://api.github.com/repos/ggml-org/llama.cpp/contents/conversion'
    try:
        with urllib.request.urlopen(api, timeout=25) as r:
            items = json.loads(r.read().decode())
        cdir = os.path.join(WORK, 'conversion')
        os.makedirs(cdir, exist_ok=True)
        for it in items:
            if it['type'] == 'file' and it['name'].endswith('.py'):
                u = it['download_url']
                urllib.request.urlretrieve(u, os.path.join(cdir, it['name']))
                print('  ', it['name'])
        with open(os.path.join(cdir, '__init__.py'), 'w') as f:
            f.write('')
        print('  conversion 包已就绪')
    except Exception as e:
        print('  API 也失败:', e)
