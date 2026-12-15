# -*- coding: utf-8 -*-
"""虚拟机侧：给 Ollama 安装包找一条能走通的下载源。"""
import os, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
OUT = r'D:\models\OllamaSetup.exe'

SOURCES = [
    ('ollama.com', 'https://ollama.com/download/OllamaSetup.exe'),
    ('ghproxy', 'https://mirror.ghproxy.com/https://github.com/ollama/ollama/releases/download/v0.40.18/OllamaSetup.exe'),
    ('ghfast', 'https://ghfast.top/https://github.com/ollama/ollama/releases/download/v0.40.18/OllamaSetup.exe'),
    ('gh-proxy', 'https://gh-proxy.com/https://github.com/ollama/ollama/releases/download/v0.40.18/OllamaSetup.exe'),
    ('moeyy', 'https://github.moeyy.xyz/https://github.com/ollama/ollama/releases/download/v0.40.18/OllamaSetup.exe'),
]

for name, url in SOURCES:
    print('\n=== %s ===' % name)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        # 先只取头部确认可达
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=20) as r:
            total = int(r.headers.get('Content-Length') or 0)
            print('  可达，%.0f MB' % (total / 1048576))
            # 取 20MB 测速
            n = 0
            while n < 20 * 1048576:
                c = r.read(262144)
                if not c:
                    break
                n += len(c)
        dt = time.time() - t0
        sp = n / 1048576 / dt if dt > 0 else 0
        print('  测速 %.2f MB/s → 全部下载约 %.1f 分钟' % (sp, total / 1048576 / sp / 60 if sp else 99))
        if sp > 0.3:
            print('  开始完整下载…')
            t0 = time.time()
            urllib.request.urlretrieve(url, OUT)
            print('  完成 %.1f MB，%.1f 分钟' % (os.path.getsize(OUT) / 1048576, (time.time() - t0) / 60))
            break
    except Exception as e:
        print('  失败 %s: %s' % (type(e).__name__, str(e)[:80]))

print('\n=== 结果 ===')
if os.path.exists(OUT):
    print('  %s  %.1f MB' % (OUT, os.path.getsize(OUT) / 1048576))
else:
    print('  没有下载成功')
