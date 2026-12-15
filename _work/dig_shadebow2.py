# -*- coding: utf-8 -*-
"""追 ShadeBowRanged 武器定义 —— 这才是「一次射几箭」的答案所在。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

def grep_files(token):
    out = []
    for dp, dn, fn in os.walk(SD1):
        for f in fn:
            if not f.endswith((".lua", ".sjson")):
                continue
            fp = os.path.join(dp, f)
            try:
                txt = open(fp, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if token in txt:
                n = txt.count(token)
                out.append((os.path.relpath(fp, KB), n, fp))
    return out

for token in ["ShadeBowRanged", "ShadeBowSideDash", "ShadeArrow"]:
    print("=" * 78)
    print("grep:", token)
    print("=" * 78)
    fs = grep_files(token)
    if not fs:
        print("  （无命中）")
    for rel, n, fp in fs:
        print("  %-46s %d 处" % (rel, n))
        txt = open(fp, encoding="utf-8", errors="ignore").read()
        lines = txt.split("\n")
        for m in list(re.finditer(r'^\s*' + re.escape(token) + r'\s*=', txt, re.M))[:2]:
            ln = txt[:m.start()].count("\n")
            print("   --- [line %d] 定义块 ---" % (ln + 1))
            depth = 0
            started = False
            for i in range(ln, min(len(lines), ln + 60)):
                s = lines[i]
                print("   %5d| %s" % (i + 1, s.rstrip()[:165]))
                depth += s.count("{") - s.count("}")
                if "{" in s:
                    started = True
                if started and depth <= 0 and i > ln:
                    break
            print()
    print()
