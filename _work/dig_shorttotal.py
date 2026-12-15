import os
import re
import base64

KB = r"D:\hades-kb"
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

lines = []

def lookup_id(tid, files=None):
    for fn in (files or os.listdir(TXT1)):
        if not fn.endswith(".sjson"):
            continue
        p = os.path.join(TXT1, fn)
        c = open(p, encoding="utf-8", errors="ignore").read()
        m = re.search(r'Id\s*=\s*"' + re.escape(tid) + r'"((?:(?!\n\s*\{)[\s\S]){0,1500}?)DisplayName\s*=\s*"([^"]+)"', c)
        if m:
            return m.group(2), fn
    return None, None

# 1) ShortTotal 形式的显示名
lines.append("=== MetaUpgrade 的 ShortTotal 解析 ===")
META = ["HealthMetaUpgrade", "HighHealthDamageMetaUpgrade", "HealthEncounterEndRegenMetaUpgrade",
        "HealthDropMetaUpgrade", "RallyMetaUpgrade", "MoneyMetaUpgrade", "InterestMetaUpgrade",
        "RareBoonDropMetaUpgrade", "EpicBoonDropMetaUpgrade"]
for t in META:
    dn, f = lookup_id(t + "_ShortTotal")
    if not dn:
        dn, f = lookup_id(t + "_ShortTotalNoIcon")
    lines.append(f"  {t} -> {dn or '(未找到)'}  [{f or '-'}]")

# 2) 成就的默认显示名机制
lines.append("")
lines.append("=== DefaultAchievement 的 DisplayName 模板 ===")
dn, f = lookup_id("DefaultAchievement")
lines.append(f"  DefaultAchievement -> {dn}  [{f}]")

lines.append("")
lines.append("=== HelpText 里 11 个 Ach 条目 ===")
p = os.path.join(TXT1, "HelpText.zh-CN.sjson")
c = open(p, encoding="utf-8", errors="ignore").read()
for m in re.finditer(r'Id\s*=\s*"(Ach\w+)"', c):
    lines.append(f"  {m.group(1)}")

lines.append("")
lines.append("=== 搜 AchFoundKeepsakes_Title / _Name 之类 ===")
for suffix in ("_Title", "_Name", "_DisplayName", "_Desc", "_Description"):
    dn, f = lookup_id("AchFoundKeepsakes" + suffix)
    lines.append(f"  AchFoundKeepsakes{suffix} -> {dn or '(未找到)'}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
