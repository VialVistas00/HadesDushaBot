import os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
fp = r"D:\hades-kb\raw\hades1\Scripts\WeaponUpgradeData.lua"
lines = open(fp, encoding="utf-8", errors="replace").read().split("\n")
for i in range(0, 60):
    print(f"{i+1:5d}| {lines[i]}")
print("....")
for i in range(195, 260):
    print(f"{i+1:5d}| {lines[i]}")
