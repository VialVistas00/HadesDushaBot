import os
import re
import base64

KB = r"D:\hades-kb"
RAW2 = os.path.join(KB, "raw", "hades2")
SD = os.path.join(RAW2, "Scripts")
TXT = os.path.join(RAW2, "Game", "Text", "zh-CN")

lines = []

# 1) 搜 SurfaceRouteLockedByTyphonKill 相关
TERMS = ["SurfaceRouteLockedByTyphonKill", "SurfaceRoute", "BiomeP", "Location_BiomeP",
         "Typhon", "SurfaceRouteUnlocked", "SurfaceProgress"]

for base_label, root in (("Scripts", SD), ("Text", TXT)):
    if not os.path.isdir(root):
        continue
    for fn in sorted(os.listdir(root)):
        p = os.path.join(root, fn)
        if not os.path.isfile(p):
            continue
        try:
            txt = open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        hits = [t for t in TERMS if t in txt]
        if hits:
            lines.append(f"[{base_label}] {fn}: {hits}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
