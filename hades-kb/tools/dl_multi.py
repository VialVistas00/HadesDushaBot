#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""并发分片下载（hf-mirror 单连接限速时用）。"""
import sys, os, time, requests
from concurrent.futures import ThreadPoolExecutor, as_completed

def fetch(url, out, threads=16, chunk=None):
    head = requests.head(url, allow_redirects=True, timeout=20)
    size = int(head.headers.get('content-length', 0))
    if not size:
        r = requests.get(url, stream=True, timeout=20)
        size = int(r.headers.get('content-length', 0))
    if not size:
        sys.exit('拿不到文件大小')
    print(f'总大小 {size/1e6:.1f} MB，{threads} 线程', flush=True)

    part = chunk or (size // threads + 1)
    ranges = [(i, min(i + part - 1, size - 1)) for i in range(0, size, part)]
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    tmp = out + '.partial'
    with open(tmp, 'wb') as f:
        f.truncate(size)

    done = [0]
    t0 = time.time()

    def grab(rng):
        s, e = rng
        for attempt in range(6):
            try:
                r = requests.get(url, headers={'Range': f'bytes={s}-{e}'}, timeout=60)
                r.raise_for_status()
                data = r.content
                with open(tmp, 'r+b') as f:
                    f.seek(s)
                    f.write(data)
                done[0] += len(data)
                return len(data)
            except Exception:
                time.sleep(2 + attempt * 2)
        return 0

    with ThreadPoolExecutor(max_workers=threads) as ex:
        futs = [ex.submit(grab, r) for r in ranges]
        last = 0
        while any(not f.done() for f in futs):
            time.sleep(3)
            cur = done[0]
            speed = (cur - last) / 3 / 1e6
            last = cur
            print(f'  {cur/1e6:.0f}/{size/1e6:.0f} MB  {speed:.2f} MB/s', flush=True)
        got = sum(f.result() for f in futs)

    if got < size:
        sys.exit(f'不完整：{got}/{size}')
    os.replace(tmp, out)
    print(f'完成 {out}  {size/1e6:.1f} MB  {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    url = sys.argv[1]
    out = sys.argv[2]
    th = int(sys.argv[3]) if len(sys.argv) > 3 else 16
    fetch(url, out, th)
