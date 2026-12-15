# -*- coding: utf-8 -*-
"""查两个残留缺口：
1) 「黑弓」到底指什么（用户俗称，bot 说没对上号）
2) 双重祝福的「每对前置」能不能成表（bot 16:44 自己查到过 OneFromEachSet）
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"

print("=" * 80)
print("一、「黑弓」线索")
print("=" * 80)
print("--- hades1 中文文本里含「黑」且含「弓」的条目 ---")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
if os.path.isdir(TXT1):
    for f in sorted(os.listdir(TXT1)):
        p = os.path.join(TXT1, f)
        if not os.path.isfile(p):
            continue
        t = open(p, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"[^}]{0,400}?DisplayName\s*=\s*"([^"]*)"', t, re.S):
            nm = m.group(2)
            if "黑" in nm and ("弓" in nm or "箭" in nm):
                ln = t[:m.start()].count("\n") + 1
                print("  %-26s:%-6d %s = %s" % (f, ln, m.group(1), nm))

print()
print("--- hades1 Scripts 里 Bow 相关且带 Black/Dark 的标识符 ---")
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
for f in sorted(os.listdir(SD1)):
    if not f.endswith(".lua"):
        continue
    p = os.path.join(SD1, f)
    t = open(p, encoding="utf-8", errors="ignore").read()
    for pat in [r"\w*Black\w*Bow\w*", r"\w*Bow\w*Black\w*", r"\w*Dark\w*Bow\w*"]:
        for m in list(re.finditer(pat, t))[:2]:
            ln = t[:m.start()].count("\n") + 1
            print("  %-26s:%-6d %s" % (f, ln, m.group(0)))

print()
print("=" * 80)
print("二、双重祝福：hades2 里 IsDuoBoon 的条目与前置结构")
print("=" * 80)
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
total = 0
files = {}
for f in sorted(os.listdir(SD2)):
    if not f.startswith("TraitData") or not f.endswith(".lua"):
        continue
    p = os.path.join(SD2, f)
    t = open(p, encoding="utf-8", errors="ignore").read()
    n = len(re.findall(r"IsDuoBoon\s*=\s*true", t))
    if n:
        files[f] = n
        total += n
print("  含 IsDuoBoon=true 的文件:", files)
print("  合计:", total, "个双重祝福条目")

print()
print("  --- 结构样本：OneFromEachSet 出现处 ---")
for f in sorted(os.listdir(SD2)):
    if not f.startswith("TraitData") or not f.endswith(".lua"):
        continue
    p = os.path.join(SD2, f)
    t = open(p, encoding="utf-8", errors="ignore").read()
    ms = list(re.finditer(r"OneFromEachSet", t))
    if ms:
        print("  %-30s %d 处" % (f, len(ms)))
        for m in ms[:3]:
            ln = t[:m.start()].count("\n") + 1
            ls = t.split("\n")
            for k in range(ln - 1, min(len(ls), ln + 8)):
                print("      %5d| %s" % (k + 1, ls[k].rstrip()[:130]))
            print()
        break
