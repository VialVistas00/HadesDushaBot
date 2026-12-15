# -*- coding: utf-8 -*-
"""Hades I 里 Artemis 的「对护甲敌人暴击造成更高伤害」祝福。
用户纠正：是一代猎神祝福，效果是暴击对有护甲敌人更高伤害。
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

print("=" * 82)
print("一、hades1 TraitData.lua 里含 Armor 的 trait 定义")
print("=" * 82)
p = os.path.join(SD1, "TraitData.lua")
lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
print("  行数:", len(lines))
cur = None
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m:
        cur = m.group(1)
        continue
    if "Armor" in l and cur:
        print("  %-34s line %-5d %s" % (cur, i + 1, l.strip()[:120]))

print()
print("=" * 82)
print("二、hades1 里所有 Artemis 系 trait 名")
print("=" * 82)
art = []
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m and "Artemis" in m.group(1):
        art.append((m.group(1), i + 1))
for n, ln in art:
    print("  %-40s line %d" % (n, ln))

print()
print("=" * 82)
print("三、hades1 中文文本里含「护甲」的条目")
print("=" * 82)
if os.path.isdir(TXT):
    for f in sorted(os.listdir(TXT)):
        p2 = os.path.join(TXT, f)
        if not os.path.isfile(p2):
            continue
        t = open(p2, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"护甲", t):
            ln = t[:m.start()].count("\n") + 1
            back = t[max(0, m.start() - 500): m.start()]
            idm = list(re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"', back))
            tid = idm[-1].group(1) if idm else "?"
            seg = t[max(0, m.start() - 80): m.start() + 140].replace("\n", " ")
            print("  %-22s:%-6d [%s]" % (f, ln, tid))
            print("       …%s…" % seg)
            break

print()
print("=" * 82)
print("四、hades1 中文文本里含「暴击」且含「护甲」的完整条目")
print("=" * 82)
if os.path.isdir(TXT):
    for f in sorted(os.listdir(TXT)):
        p2 = os.path.join(TXT, f)
        if not os.path.isfile(p2):
            continue
        t = open(p2, encoding="utf-8", errors="ignore").read()
        # 按条目块切
        for m in re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"\s*\n\s*DisplayName\s*=\s*"([^"]*)"'
                             r'(?:\s*\n\s*Description\s*=\s*"((?:[^"\\]|\\.)*)")?', t):
            tid, nm, ds = m.group(1), m.group(2), (m.group(3) or "")
            if "暴击" in ds and "护甲" in ds:
                ln = t[:m.start()].count("\n") + 1
                print("  %-20s:%-6d %-28s = %s" % (f, ln, tid, nm))
                print("       %s" % ds[:240].replace("\\\\n", " "))
