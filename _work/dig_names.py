import os
import re
import json
import base64

KB = r"D:\hades-kb"
RAW1 = os.path.join(KB, "raw", "hades1")
TXT = os.path.join(RAW1, "Game", "Text", "zh-CN")

lines = []

# 从 HelpText.zh-CN.sjson 里解析所有 Id -> DisplayName / Description
p = os.path.join(TXT, "HelpText.zh-CN.sjson")
txt = open(p, encoding="utf-8", errors="ignore").read()

# 找所有武器相关条目
lines.append("=== 武器名（Weapon 相关 Id）===")
pat = re.compile(r'Id\s*=\s*"([^"]*(?:Weapon|Blade|Spear|Shield|Bow|Fist|Gun|Aegis|Exagryph|Varatha|Stygius|Coronacht|Malphon)[^"]*)"[^{]*?\{', re.S)
seen = set()
for m in pat.finditer(txt):
    tid = m.group(1)
    if tid in seen:
        continue
    seen.add(tid)
    seg = txt[m.end(): m.end() + 800]
    dn = re.search(r'DisplayName\s*=\s*"([^"]+)"', seg)
    if dn and len(seen) < 60:
        lines.append(f"  {tid} -> {dn.group(1)}")

# 所有形态（Aspect）
lines.append("")
lines.append("=== 所有 Aspect 条目 ===")
pat2 = re.compile(r'Id\s*=\s*"([^"]*Aspect[^"]*)"[^{]*?\{', re.S)
seen2 = set()
for m in pat2.finditer(txt):
    tid = m.group(1)
    if tid in seen2:
        continue
    seen2.add(tid)
    seg = txt[m.end(): m.end() + 800]
    dn = re.search(r'DisplayName\s*=\s*"([^"]+)"', seg)
    if dn and len(seen2) < 50:
        lines.append(f"  {tid} -> {dn.group(1)}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
