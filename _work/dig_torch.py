# -*- coding: utf-8 -*-
"""下钻：暗影之炬火（Umbral Flames）特技的冷却，到底吃不吃攻速。"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
FP = os.path.join(SD2, "WeaponData_Torch.lua")
print("WeaponData_Torch.lua 存在:", os.path.isfile(FP))
if not os.path.isfile(FP):
    sys.exit(0)
lines = open(FP, encoding="utf-8", errors="ignore").read().split("\n")
print("行数:", len(lines))

print()
print("=" * 78)
print("一、顶层键")
print("=" * 78)
for i, l in enumerate(lines):
    m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", l)
    if m:
        print("  %-44s line %d" % (m.group(1), i + 1))

print()
print("=" * 78)
print("二、WeaponTorchSpecial 完整定义")
print("=" * 78)
start = None
for i, l in enumerate(lines):
    if re.match(r"^\tWeaponTorchSpecial\s*=\s*$", l):
        start = i
        break
if start is not None:
    depth = 0
    started = False
    for i in range(start, min(len(lines), start + 90)):
        s = lines[i]
        print("%5d| %s" % (i + 1, s.rstrip()[:150]))
        depth += s.count("{") - s.count("}")
        if "{" in s:
            started = True
        if started and depth <= 0 and i > start:
            break
else:
    print("  未找到 WeaponTorchSpecial")

print()
print("=" * 78)
print("三、全文件里 Cooldown / Speed / AttackSpeed 相关字段")
print("=" * 78)
for i, l in enumerate(lines):
    if re.search(r"Cooldown|Speed|Rate|Delay|AttackSpeed", l):
        print("%5d| %s" % (i + 1, l.rstrip()[:150]))
