import os
import json
import base64
import re

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
RAW2 = os.path.join(KB, "raw", "hades2")

lines = []

# 1) 存档相关：找 Save 路径、文件名的真实定义
lines.append("=== 1. 存档路径相关（搜 save/savegame/SavePath）===")
pat_save = re.compile(r"(save|Save)[A-Za-z]*(Path|Dir|Folder|File)", re.I)
for root in (RAW1, RAW2):
    if not os.path.isdir(root):
        continue
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".lua"):
                continue
            p = os.path.join(dirpath, fn)
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            for m in pat_save.finditer(txt):
                line_start = txt.rfind("\n", 0, m.start()) + 1
                line_end = txt.find("\n", m.end())
                seg = txt[line_start:line_end].strip()
                if len(seg) < 200:
                    rel = os.path.relpath(p, KB)
                    lines.append(f"  {rel}: {seg[:150]}")
                if len(lines) > 40:
                    break
            if len(lines) > 40:
                break
        if len(lines) > 40:
            break
    if len(lines) > 40:
        break

lines.append("")
lines.append("=== 2. hades2 剧情章节/区域名（找 Biome / Region / Chapter）===")
found = 0
for root in (RAW2,):
    if not os.path.isdir(root):
        continue
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if fn in ("BiomeData.lua", "RoomData.lua", "EncounterData.lua", "RunLogicData.lua"):
                p = os.path.join(dirpath, fn)
                rel = os.path.relpath(p, KB)
                txt = open(p, encoding="utf-8", errors="ignore").read()
                lines.append(f"  [FOUND] {rel}  ({len(txt)} 字符)")
                found += 1
                if found > 6:
                    break
        if found > 6:
            break

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
