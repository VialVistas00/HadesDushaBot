# -*- coding: utf-8 -*-
"""从阿里镜像下 torch wheel（支持续传），然后本地 pip install。"""
import os, subprocess, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

URL = 'https://mirrors.aliyun.com/pytorch-wheels/cu124/torch-2.6.0%2Bcu124-cp313-cp313-win_amd64.whl'
OUTDIR = r'D:\venvs\wheels'
os.makedirs(OUTDIR, exist_ok=True)
DEST = os.path.join(OUTDIR, 'torch-2.6.0+cu124-cp313-cp313-win_amd64.whl')
PY = r'D:\venvs\hades-infer\Scripts\python.exe'


def log(msg):
    print(msg, flush=True)
    with open(r'D:\venvs\dl_torch.log', 'a', encoding='utf-8') as f:
        f.write(msg + '\n')


log('=== 开始 %s ===' % time.strftime('%H:%M:%S'))

# ── 断点续传下载 ────────────────────────────────────────────
have = os.path.getsize(DEST) if os.path.exists(DEST) else 0
req = urllib.request.Request(URL)
if have:
    req.add_header('Range', 'bytes=%d-' % have)
    log('  续传，已有 %.0f MB' % (have / 1048576))

t0 = time.time()
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        total = int(r.headers.get('Content-Length') or 0) + have
        mode = 'ab' if have else 'wb'
        with open(DEST, mode) as f:
            n = have
            last_report = 0
            while True:
                c = r.read(1048576)
                if not c:
                    break
                f.write(c)
                n += len(c)
                mb = n / 1048576
                if mb - last_report >= 100:
                    el = time.time() - t0
                    sp = (n - have) / 1048576 / el if el > 0 else 0
                    log('  %.0f / %.0f MB  %.2f MB/s  剩 %.0f 分钟'
                        % (mb, total / 1048576, sp,
                           (total - n) / 1048576 / sp / 60 if sp > 0 else 0))
                    last_report = mb
except Exception as e:
    log('  下载中断: %s %s' % (type(e).__name__, str(e)[:100]))

sz = os.path.getsize(DEST)
log('  完成 %.0f MB，耗时 %.1f 分钟' % (sz / 1048576, (time.time() - t0) / 60))

if sz < 2000 * 1024 * 1024:
    log('!!! 文件不完整，退出')
    sys.exit(1)

# ── 本地安装 ────────────────────────────────────────────────
log('=== 本地安装 torch ===')
r = subprocess.run([PY, '-m', 'pip', 'install', '--no-deps', DEST],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
log((r.stdout or '')[-500:] + (r.stderr or '')[-300:])

# ── 补 torch 自己的依赖（走浙大镜像，快）──────────────────
log('=== 补依赖 ===')
r = subprocess.run([PY, '-m', 'pip', 'install', '-q',
                    'filelock', 'typing-extensions', 'networkx', 'jinja2',
                    'fsspec', 'setuptools', 'sympy', 'mpmath',
                    '-i', 'https://mirrors.zju.edu.cn/pypi/web/simple'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
log((r.stdout or '')[-300:] + (r.stderr or '')[-300:])

# ── 验证 ────────────────────────────────────────────────────
log('=== 验证 ===')
r = subprocess.run([PY, '-c',
                    'import torch;'
                    'print("torch", torch.__version__);'
                    'print("cuda", torch.cuda.is_available());'
                    'print("dev", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "-");'
                    'print("vram", round(torch.cuda.get_device_properties(0).total_memory/2**30,1) if torch.cuda.is_available() else 0)'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
log((r.stdout or '') + (r.stderr or '')[-400:])
log('READY')
