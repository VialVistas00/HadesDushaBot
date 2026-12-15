# -*- coding: utf-8 -*-
"""测国内 pytorch 镜像有没有 torch-2.6.0+cu124-win_amd64 wheels，以及下载速度。"""
import sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

WHEEL = 'torch-2.6.0%2Bcu124-cp313-cp313-win_amd64.whl'
CANDIDATES = [
    ('清华', 'https://mirrors.tuna.tsinghua.edu.cn/pytorch-wheels/cu124/' + WHEEL),
    ('阿里', 'https://mirrors.aliyun.com/pytorch-wheels/cu124/' + WHEEL),
    ('官方', 'https://download.pytorch.org/whl/cu124/' + WHEEL),
]

for name, url in CANDIDATES:
    print('\n=== %s ===' % name)
    # 先 HEAD 看存在性
    try:
        req = urllib.request.Request(url, method='HEAD')
        with urllib.request.urlopen(req, timeout=20) as r:
            size = int(r.headers.get('Content-Length') or 0)
            print('  状态 %d, 大小 %.0f MB' % (r.status, size / 1048576))
    except Exception as e:
        print('  HEAD 失败:', type(e).__name__, str(e)[:90])
        continue
    # 再 Range 取 40MB 测速
    try:
        req = urllib.request.Request(url)
        req.add_header('Range', 'bytes=0-41943039')
        t = time.time()
        n = 0
        with urllib.request.urlopen(req, timeout=25) as r:
            while n < 41943040:
                c = r.read(262144)
                if not c:
                    break
                n += len(c)
        dt = time.time() - t
        print('  %.1f MB / %.1f s = %.2f MB/s  → 2532MB 需 %.0f 分钟'
              % (n / 1048576, dt, n / 1048576 / dt, 2532 / (n / 1048576 / dt) / 60))
    except Exception as e:
        print('  测速失败:', type(e).__name__, str(e)[:90])
