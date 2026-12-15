# -*- coding: utf-8 -*-
"""核查 bot 这段回答：
1) 「破甲暴击」——它说只取到前置（Artemis 系，LootData.lua:3946），数值没取到
2) 「炉火（Hestia）× 赫拉（Hera）」是否有双重祝福
"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")

print("=" * 82)
print("一、LootData.lua:3946 附近（bot 引用的行号）")
print("=" * 82)
p = os.path.join(SD2, "LootData.lua")
if os.path.isfile(p):
    lines = open(p, encoding="utf-8", errors="ignore").read().split("\n")
    print("  总行数:", len(lines))
    for i in range(max(0, 3935), min(len(lines), 3960)):
        print("%5d| %s" % (i + 1, lines[i].rstrip()[:150]))

print()
print("=" * 82)
print("二、中文文本里的「破甲」")
print("=" * 82)
TXT = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")
if os.path.isdir(TXT):
    for f in sorted(os.listdir(TXT)):
        p = os.path.join(TXT, f)
        if not os.path.isfile(p):
            continue
        t = open(p, encoding="utf-8", errors="ignore").read()
        for m in list(re.finditer(r"破甲", t))[:6]:
            ln = t[:m.start()].count("\n") + 1
            # 往上找 Id
            back = t[max(0, m.start() - 500): m.start()]
            idm = list(re.finditer(r'Id\s*=\s*"([A-Za-z0-9_]+)"', back))
            tid = idm[-1].group(1) if idm else "?"
            seg = t[m.start() - 60: m.start() + 120].replace("\n", " ")
            print("  %-22s:%-6d [%s]" % (f, ln, tid))
            print("       …%s…" % seg)

print()
print("=" * 82)
print("三、Hestia（炉火）参与的双重祝福配对")
print("=" * 82)
p2 = os.path.join(SD2, "TraitData.lua")
t2 = open(p2, encoding="utf-8", errors="ignore").read()
lines2 = t2.split("\n")
# 找 OneFromEachSet 块，判断是否同时含 Hestia 与其它神
blocks = []
i = 0
while i < len(lines2):
    if "OneFromEachSet" in lines2[i]:
        # 往上找条目名
        name = None
        for k in range(i, max(0, i - 40), -1):
            m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", lines2[k])
            if m:
                name = m.group(1); break
        # 收集块内容
        j = i
        depth = 0
        started = False
        body = []
        while j < len(lines2) and j < i + 30:
            s = lines2[j]
            body.append(s)
            depth += s.count("{") - s.count("}")
            if "{" in s:
                started = True
            if started and depth <= 0 and j > i:
                break
            j += 1
        blocks.append((name, i + 1, "\n".join(body)))
        i = j + 1
        continue
    i += 1

print("  共 %d 个 OneFromEachSet 块" % len(blocks))
GODS = ["Aphrodite", "Apollo", "Demeter", "Hephaestus", "Hera", "Hestia",
        "Poseidon", "Zeus", "Artemis", "Ares"]
print()
print("  含 Hestia 的块：")
for name, ln, body in blocks:
    if "Hestia" in body:
        gods = sorted({g for g in GODS if g in body})
        print("    %-34s line %-5d 涉及神: %s" % (name, ln, gods))

print()
print("  含 Hera 的块：")
for name, ln, body in blocks:
    if "Hera" in body:
        gods = sorted({g for g in GODS if g in body})
        print("    %-34s line %-5d 涉及神: %s" % (name, ln, gods))

print()
print("  同时含 Hestia 和 Hera 的块：")
hit = False
for name, ln, body in blocks:
    if "Hestia" in body and "Hera" in body:
        hit = True
        print("    %-34s line %d" % (name, ln))
if not hit:
    print("    （无）—— 与 bot 的说法一致")
