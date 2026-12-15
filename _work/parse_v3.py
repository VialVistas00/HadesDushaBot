import io
import sys
import os
import re
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")

wud = open(os.path.join(SD1, "WeaponUpgradeData.lua"), encoding="utf-8", errors="ignore").read()
wlines = wud.split("\n")
help_txt = open(os.path.join(TXT1, "HelpText.zh-CN.sjson"), encoding="utf-8", errors="ignore").read()
dlg = json.loads(open(os.path.join(KB, "index", "dialogs.json"), encoding="utf-8").read())

WEAPONS = [
    ("SwordWeapon", "剑", "冥界之刃"),
    ("SpearWeapon", "矛", "永恒之矛"),
    ("ShieldWeapon", "盾", "混沌之盾"),
    ("BowWeapon", "弓", "索心弓"),
    ("FistWeapon", "拳", "双子之拳"),
    ("GunWeapon", "炮", "狮鹫坚炮"),
]
CN_NUM = {1: "一", 2: "二", 3: "三", 4: "四"}
SPEAKER_CN = {
    "Nyx": "倪克斯", "Achilles": "阿喀琉斯", "Chaos": "卡俄斯", "Artemis": "阿尔忒弥斯",
    "Minotaur": "弥诺陶洛斯", "Zeus": "宙斯", "Zagreus": "扎格列欧斯",
}


def clean_desc(s):
    s = re.sub(r"\{[^}]*\}", "", s)
    s = s.replace("\\n", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def cn_of(trait):
    m = re.search(
        r'Id\s*=\s*"' + re.escape(trait) + r'"\s*\n\s*DisplayName\s*=\s*"([^"]*)"'
        r'(?:\s*\n\s*Description\s*=\s*"((?:[^"\\]|\\.)*)")?',
        help_txt,
    )
    if not m:
        return "", ""
    return m.group(1), clean_desc(m.group(2) or "")


# ── 按数组位置解析每个武器的 4 个形态 ──────────────────────────────────
parsed = {}  # (weapon, idx) -> dict
for wname, short, wcn in WEAPONS:
    m = re.search(r"^\t" + wname + r"\s*=\s*$", wud, re.M)
    if not m:
        continue
    start_line = wud[: m.start()].count("\n")
    i = start_line
    while i < len(wlines) and wlines[i].strip() != "{":
        i += 1
    base = len(wlines[i]) - len(wlines[i].lstrip("\t"))
    i += 1

    idx = 0
    while i < len(wlines):
        line = wlines[i]
        ind = len(line) - len(line.lstrip("\t"))
        stripped = line.strip()

        # 武器段结束
        if stripped == "}" and ind == base:
            break

        if stripped == "{" and ind == base + 1:
            depth = 0
            j = i
            while j < len(wlines):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    break
                j += 1
            idx += 1
            if idx > 4:
                i = j + 1
                continue
            seg = "\n".join(x for x in wlines[i: j + 1] if not x.strip().startswith("--"))
            tm = re.search(r'TraitName\s*=\s*"([^"]+)"', seg)
            rm = re.search(r'RequiredInvestmentTraitName\s*=\s*"([^"]+)"', seg)
            cm = re.search(r'Costs\s*=\s*\{([^}]*)\}', seg)
            qm = re.findall(r'RequiredTextLines\s*=\s*\{([^}]*)\}', seg)
            trait = tm.group(1) if tm else (rm.group(1) if rm else None)
            costs = [x.strip() for x in (cm.group(1).split(",") if cm else []) if x.strip()]
            events = []
            for q in qm:
                for e in q.split(","):
                    e = e.strip().strip('"')
                    if e:
                        events.append(e)
            parsed[(wname, idx)] = {
                "trait": trait, "costs": costs, "events": events,
                "line": i + 1, "short": short, "wcn": wcn,
            }
            i = j + 1
            continue
        i += 1

# 校验：每个武器正好 4 个
print("=== 解析结果 ===")
for wname, short, wcn in WEAPONS:
    ks = sorted(k[1] for k in parsed if k[0] == wname)
    traits = [parsed[(wname, k)]["trait"] for k in ks]
    print("%s %s: %d 个 -> %s" % (short, wcn, len(ks), ", ".join(str(t) for t in traits)))
