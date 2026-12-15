import io
import sys
import os
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SD1 = r"D:\hades-kb\raw\hades1\Scripts"

print("=== BuffFutureRarity 全库搜索 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "BuffFutureRarity" in c:
        lines = c.split("\n")
        print("\n--- %s (%d 处) ---" % (fn, c.count("BuffFutureRarity")))
        for i, l in enumerate(lines):
            if "BuffFutureRarity" in l:
                print("  L%d: %s" % (i + 1, l.strip()[:145]))

print("\n\n=== EurydiceBuff 的调用方 / 参数来源 ===")
for fn in sorted(os.listdir(SD1)):
    if not fn.endswith(".lua"):
        continue
    p = os.path.join(SD1, fn)
    c = open(p, encoding="utf-8", errors="ignore").read()
    if "EurydiceBuff" in c:
        lines = c.split("\n")
        print("\n--- %s (%d 处) ---" % (fn, c.count("EurydiceBuff")))
        for i, l in enumerate(lines):
            if "EurydiceBuff" in l:
                print("  L%d: %s" % (i + 1, l.strip()[:145]))
