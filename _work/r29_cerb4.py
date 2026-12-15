import os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
fp = os.path.join(r"D:\hades-kb\raw\hades1\Scripts", "RoomDataStyx.lua")
lines = open(fp, encoding="utf-8", errors="replace").read().split("\n")
for i in range(588, 740):
    print(f"{i+1:5d}| {lines[i]}")
