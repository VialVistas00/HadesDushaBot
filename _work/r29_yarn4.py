import os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
fp = os.path.join(r"D:\hades-kb\raw\hades1\Scripts", "RoomManager.lua")
lines = open(fp, encoding="utf-8", errors="replace").read().split("\n")
for i in range(2699, 2790):
    if i < len(lines):
        print(f"{i+1:5d}| {lines[i]}")
