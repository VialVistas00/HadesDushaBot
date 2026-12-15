# -*- coding: utf-8 -*-
"""查 hades2 双重祝福（Duo Boon）的源码机制，不能凭印象。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

print("=" * 78)
print("一、Scripts 里含 DuoBoon 的文件")
print("=" * 78)
for f in sorted(os.listdir(SD2)):
    fp = os.path.join(SD2, f)
    if not os.path.isfile(fp) or not f.endswith(".lua"):
        continue
    t = open(fp, encoding="utf-8", errors="ignore").read()
    n = t.count("DuoBoon")
    if n:
        print("  %-44s %d" % (f, n))

print()
print("=" * 78)
print("二、DuoBoon 相关规则的代码位置（找判定条件）")
print("=" * 78)
for dp, dn, fn in os.walk(SD2):
    for f in fn:
        if not f.endswith(".lua"):
            continue
        fp = os.path.join(dp, f)
        t = open(fp, encoding="utf-8", errors="ignore").read()
        if "DuoBoon" not in t:
            continue
        ls = t.split("\n")
        for i, l in enumerate(ls):
            if re.search(r"DuoBoon", l) and re.search(r"Require|Allowed|Chance|Count|Condition|if ", l):
                print("  %-40s :%-6d %s" % (f, i + 1, l.strip()[:120]))

print()
print("=" * 78)
print("三、一个具体 DuoBoon 条目做样本（看结构）")
print("=" * 78)
cnt = 0
for f in sorted(os.listdir(SD2)):
    if not f.startswith("TraitData_") or not f.endswith(".lua"):
        continue
    fp = os.path.join(SD2, f)
    t = open(fp, encoding="utf-8", errors="ignore").read()
    if "DuoBoon" not in t:
        continue
    ls = t.split("\n")
    for i, l in enumerate(ls):
        if re.match(r"^\t[A-Za-z0-9_]+\s*=\s*$", l) and "DuoBoon" in l:
            print("--- %s : line %d ---" % (f, i + 1))
            depth = 0
            started = False
            for k in range(i, min(len(ls), i + 34)):
                s = ls[k]
                print("  %5d| %s" % (k + 1, s.rstrip()[:145]))
                depth += s.count("{") - s.count("}")
                if "{" in s:
                    started = True
                if started and depth <= 0 and k > i:
                    break
            cnt += 1
            break
    if cnt >= 2:
        break

print()
print("=" * 78)
print("四、中文文本里「双重祝福」的官方说法")
print("=" * 78)
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")
if os.path.isdir(TXT):
    for f in sorted(os.listdir(TXT)):
        fp = os.path.join(TXT, f)
        if not os.path.isfile(fp):
            continue
        t = open(fp, encoding="utf-8", errors="ignore").read()
        for m in list(re.finditer(r"双重祝福|双神祝福", t))[:3]:
            ln = t[:m.start()].count("\n") + 1
            seg = t[max(0, m.start() - 60): m.start() + 90].replace("\n", " ")
            print("  %s:%d  …%s…" % (f, ln, seg))
else:
    print("  中文 Text 目录不存在")
