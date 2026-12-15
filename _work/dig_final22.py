# -*- coding: utf-8 -*-
"""最后一跳：箭数到底在不在文本资源里；顺带查「马头」。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")

print("=" * 78)
print("一、Scripts 目录里含 Arrow 的文件（按命中数）")
print("=" * 78)
cnt = []
for f in sorted(os.listdir(SD1)):
    fp = os.path.join(SD1, f)
    if not os.path.isfile(fp) or not f.endswith((".lua", ".sjson")):
        continue
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    n = txt.count("Arrow")
    if n:
        cnt.append((n, f))
cnt.sort(reverse=True)
for n, f in cnt[:12]:
    print("  %-40s %d" % (f, n))

print()
print("=" * 78)
print("二、ProjectileData.lua 里弓箭类条目（找箭数/散射字段）")
print("=" * 78)
for name in ["ProjectileData.lua", "ProjectileData_Hades.lua"]:
    fp = os.path.join(SD1, name)
    if not os.path.isfile(fp):
        print("  %s 不存在" % name)
        continue
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    lines = txt.split("\n")
    print("  %s 存在，%d 行" % (name, len(lines)))
    for pat in ["NumProjectiles", "ProjectileCount", "Burst", "Spread", "Angle"]:
        ms = list(re.finditer(pat, txt))
        print("    含 %-16s %d 处" % (pat, len(ms)))

print()
print("=" * 78)
print("三、ShadeBow 的全部相关 ID（EnemySets / EncounterData）")
print("=" * 78)
for f in ["EnemySets.lua", "EncounterData.lua", "CodexData.lua"]:
    fp = os.path.join(SD1, f)
    if not os.path.isfile(fp):
        continue
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    lines = txt.split("\n")
    for i, l in enumerate(lines):
        if "ShadeBow" in l and ("=" in l or "{" in l):
            print("  %-16s :%-5d %s" % (f, i + 1, l.strip()[:130]))

print()
print("=" * 78)
print("四、CodexData 里 ShadeBowUnit 的图鉴描述（官方怎么形容它）")
print("=" * 78)
fp = os.path.join(SD1, "CodexData.lua")
if os.path.isfile(fp):
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    lines = txt.split("\n")
    for i, l in enumerate(lines):
        if "ShadeBowUnit" in l:
            for k in range(max(0, i - 2), min(len(lines), i + 18)):
                print("  %5d| %s" % (k + 1, lines[k].rstrip()[:150]))
            print()
            break

print("=" * 78)
print("五、查「马头」：NPCData / 台词里含「马」的角色")
print("=" * 78)
hits = 0
for f in ["NPCData.lua", "CodexData.lua"]:
    fp = os.path.join(SD1, f)
    if not os.path.isfile(fp):
        continue
    txt = open(fp, encoding="utf-8", errors="ignore").read()
    lines = txt.split("\n")
    for i, l in enumerate(lines):
        if re.search(r"马头|马面|半人马|Horse|Centaur", l):
            print("  %-14s :%-6d %s" % (f, i + 1, l.strip()[:130]))
            hits += 1
            if hits > 14:
                break
    if hits > 14:
        break
if hits == 0:
    print("  （NPCData/CodexData 里没有马头/半人马相关条目）")

print()
print("  Text 目录里 grep「马头」：")
TXT = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
if os.path.isdir(TXT):
    for f in sorted(os.listdir(TXT)):
        fp = os.path.join(TXT, f)
        if not os.path.isfile(fp):
            continue
        txt = open(fp, encoding="utf-8", errors="ignore").read()
        for m in list(re.finditer(r"马头", txt))[:3]:
            ln = txt[:m.start()].count("\n") + 1
            seg = txt[max(0, m.start() - 80): m.start() + 80].replace("\n", " ")
            print("    %s:%d  …%s…" % (f, ln, seg))
