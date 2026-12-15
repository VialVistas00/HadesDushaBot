# -*- coding: utf-8 -*-
"""本轮巡检前置：备份将被改动的文件。"""
import os, shutil, time, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

KB = r'D:\hades-kb'
ts = time.strftime('%Y%m%d-%H%M%S')
bakdir = os.path.join(KB, '_work', 'bak-r29-' + ts)
os.makedirs(bakdir, exist_ok=True)

targets = [
    (os.path.join(KB, 'tools', 'merge_faq.py'), 'merge_faq.py'),
    (os.path.join(KB, 'index', 'recipe_lib.json'), 'recipe_lib.json'),
    (os.path.join(KB, 'index', 'faq_index.json'), 'faq_index.json'),
    (os.path.join(KB, 'tools', 'scan_gaps.py'), 'scan_gaps.py'),
]
for src, name in targets:
    if os.path.isfile(src):
        dst = os.path.join(bakdir, name)
        shutil.copy2(src, dst)
        print(f'[BAK] {src} -> {dst} ({os.path.getsize(dst)} bytes)')
    else:
        print(f'[SKIP] {src} 不存在')

# data 目录整份快照
srcdir = os.path.join(KB, 'data')
dstdir = os.path.join(bakdir, 'data')
shutil.copytree(srcdir, dstdir)
n = len(os.listdir(dstdir))
print(f'[BAK] data/ -> {dstdir} ({n} 个文件)')
