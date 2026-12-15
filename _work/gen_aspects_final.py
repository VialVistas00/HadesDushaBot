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
    ("SwordWeapon", "剑", "冥界之刃", {1: "扎格列欧斯形态", 2: "涅墨西斯形态", 3: "波塞冬形态", 4: "亚瑟形态"}),
    ("SpearWeapon", "矛", "永恒之矛", {1: "扎格列欧斯形态", 2: "阿喀琉斯形态", 3: "哈迪斯形态", 4: "关羽形态"}),
    ("ShieldWeapon", "盾", "混沌之盾", {1: "扎格列欧斯形态", 2: "卡俄斯形态", 3: "宙斯形态", 4: "贝奥武夫形态"}),
    ("BowWeapon", "弓", "索心弓", {1: "扎格列欧斯形态", 2: "喀戎形态", 3: "赫拉形态", 4: "罗摩形态"}),
    ("FistWeapon", "拳", "双子之拳", {1: "扎格列欧斯形态", 2: "塔罗斯形态", 3: "得墨忒尔形态", 4: "吉尔伽美什形态"}),
    ("GunWeapon", "炮", "狮鹫坚炮", {1: "扎格列欧斯形态", 2: "厄里斯形态", 3: "赫斯提亚形态", 4: "路西法形态"}),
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


def parse_weapon(wname):
    m = re.search(r"^\t" + wname + r"\s*=\s*$", wud, re.M)
    if not m:
        return {}
    start = wud[: m.start()].count("\n")
    i = start
    while i < len(wlines) and wlines[i].strip() != "{":
        i += 1
    base = len(wlines[i]) - len(wlines[i].lstrip("\t"))
    i += 1
    out = {}
    idx = 0
    while i < len(wlines):
        line = wlines[i]
        ind = len(line) - len(line.lstrip("\t"))
        st = line.strip()
        if st == "}" and ind == base:
            break
        if st == "{" and ind == base + 1:
            depth = 0
            j = i
            while j < len(wlines):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    break
                j += 1
            idx += 1
            if idx <= 4:
                seg = "\n".join(x for x in wlines[i: j + 1] if not x.strip().startswith("--"))
                tm = re.search(r'TraitName\s*=\s*"([^"]+)"', seg)
                rm = re.search(r'RequiredInvestmentTraitName\s*=\s*"([^"]+)"', seg)
                cm = re.search(r'Costs\s*=\s*\{([^}]*)\}', seg)
                qs = re.findall(r'RequiredTextLines\s*=\s*\{([^}]*)\}', seg)
                trait = tm.group(1) if tm else (rm.group(1) if rm else None)
                costs = [x.strip() for x in (cm.group(1).split(",") if cm else []) if x.strip()]
                events = []
                for q in qs:
                    for e in q.split(","):
                        e = e.strip().strip('"')
                        if e:
                            events.append(e)
                out[idx] = {"trait": trait, "costs": costs, "events": events, "line": i + 1}
            i = j + 1
            continue
        i += 1
    return out


entries = []
for wname, short, wcn, NAMES in WEAPONS:
    data = parse_weapon(wname)
    for idx in (1, 2, 3, 4):
        d = data.get(idx)
        if not d or not d["trait"]:
            print("[!] 缺 %s 形态%d" % (wcn, idx))
            continue
        trait = d["trait"]
        name = NAMES[idx]
        dn, desc = cn_of(trait)
        costs = d["costs"] or ["1", "1", "1", "1", "1"]
        events = d["events"]
        cost_str = "、".join(costs)

        A = []
        A.append("【%s%d · %s「%s」】\n" % (short, idx, wcn, name))
        A.append("TraitName：%s" % trait)
        if dn and dn.strip() and dn.strip() != name:
            A.append("官方显示名：%s" % dn.strip())
        A.append("")

        if idx == 1:
            A.append("【解锁方式】")
            A.append("默认解锁 —— 这是%s的基础形态，一开始就能用。" % wcn)
            A.append("用泰坦之血逐级升级，每级花费 %s。" % cost_str)
        elif events:
            A.append("【解锁方式：隐藏形态】")
            A.append("")
            for ev in events:
                lines = dlg.get(ev) or []
                sp = next((it.get("speaker") for it in lines if it.get("speaker")), "")
                sp_cn = SPEAKER_CN.get(sp, sp)
                A.append("要先听 %s 说的这段话：" % sp_cn)
                for it in lines[:4]:
                    spk = SPEAKER_CN.get(it.get("speaker", ""), it.get("speaker") or "旁白")
                    A.append("  %s：%s" % (spk, it.get("text", "")[:110]))
                A.append("")
            A.append("听完之后在武器形态界面用泰坦之血解锁（每级 %s）。" % cost_str)
            A.append("")
            A.append("隐藏形态还要满足这几个通用前置：")
            A.append("· 在承包商处买过「委托日志」")
            A.append("· 打开过武器形态界面")
            A.append("· 已解锁的武器形态总数 ≥ 5 个")
            A.append("· 至少通关过一次（回冥府大厅）")
        else:
            A.append("【解锁方式：普通形态，直接买】")
            A.append("")
            A.append("不需要任何对话前置 —— 直接在武器形态界面（冥府大厅的武器架）")
            A.append("用泰坦之血解锁。每级花费：%s" % cost_str)
            A.append("")
            A.append("注意：形态1 要先投过至少 1 级泰坦之血，后面的形态才会出现在列表里。")

        if desc and len(desc) > 8:
            A.append("")
            A.append("【效果】%s" % desc[:450])

        A.append("")
        A.append("【代码依据】WeaponUpgradeData.lua:%d（%s第%d项）" % (d["line"], wcn, idx))

        aliases = list(dict.fromkeys(
            [trait, name, name.replace("形态", ""),
             "%s%d" % (short, idx), "%s%s" % (short, CN_NUM[idx]),
             "%s%d是什么" % (short, idx), "%s%s是什么" % (short, CN_NUM[idx]),
             "%s的%s" % (short, name.replace("形态", "")),
             "%s%s" % (wcn, name), "%s第%d形态" % (wcn, idx),
             "%s%d怎么解锁" % (short, idx), "%s%s怎么解锁" % (short, CN_NUM[idx]),
             "%s怎么解锁" % name, "%s形态怎么开" % name.replace("形态", "")] + events
        ))

        entries.append({
            "id": trait,
            "title": "%s%d = %s%s「%s」" % (short, idx, wcn, "第%s形态" % CN_NUM[idx], name),
            "kind": "武器形态",
            "game": "hades1",
            "weapon": wcn,
            "aliases": [a for a in aliases if a],
            "answer": "\n".join(A),
            "source": "Scripts/WeaponUpgradeData.lua:%d；HelpText.zh-CN.sjson（%s）" % (d["line"], trait),
        })

P = os.path.join(KB, "data", "aspects_full.json")
open(P, "w", encoding="utf-8").write(json.dumps(
    {"_readme": "六把武器 × 四形态完整解锁链（24 条），含 NPC 原话。", "entries": entries},
    ensure_ascii=False, indent=2))

print("[OK] %d 条" % len(entries))
hid = [e for e in entries if "隐藏形态" in e["answer"]]
print("隐藏形态 %d 个：%s" % (len(hid), ", ".join(e["title"].split("「")[1].rstrip("」") for e in hid)))
