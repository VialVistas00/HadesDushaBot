import io
import sys
import os
import re
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KB = r"D:\hades-kb"
SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
DLG = os.path.join(KB, "index", "dialogs.json")

dlg = json.loads(open(DLG, encoding="utf-8").read())
help_txt = open(os.path.join(TXT1, "HelpText.zh-CN.sjson"), encoding="utf-8", errors="ignore").read()
wud = open(os.path.join(SD1, "WeaponUpgradeData.lua"), encoding="utf-8", errors="ignore").read()
wlines = wud.split("\n")

MAP = [
    ("剑", "冥界之刃", [
        ("SwordBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("SwordCriticalParryTrait", 2, "涅墨西斯形态"),
        ("DislodgeAmmoTrait", 3, "波塞冬形态"),
        ("SwordConsecrationTrait", 4, "亚瑟形态"),
    ]),
    ("矛", "永恒之矛", [
        ("SpearBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("SpearTeleportTrait", 2, "阿喀琉斯形态"),
        ("SpearWeaveTrait", 3, "哈迪斯形态"),
        ("SpearSpinTravel", 4, "关羽形态"),
    ]),
    ("盾", "混沌之盾", [
        ("ShieldBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("ShieldRushBonusProjectileTrait", 2, "卡俄斯形态"),
        ("ShieldTwoShieldTrait", 3, "宙斯形态"),
        ("ShieldLoadAmmoTrait", 4, "贝奥武夫形态"),
    ]),
    ("弓", "索心弓", [
        ("BowBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("BowMarkHomingTrait", 2, "喀戎形态"),
        ("BowLoadAmmoTrait", 3, "赫拉形态"),
        ("BowBondTrait", 4, "罗摩形态"),
    ]),
    ("拳", "双子之拳", [
        ("FistBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("FistVacuumTrait", 2, "塔罗斯形态"),
        ("FistWeaveTrait", 3, "得墨忒尔形态"),
        ("FistDetonateTrait", 4, "吉尔伽美什形态"),
    ]),
    ("炮", "狮鹫坚炮", [
        ("GunBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("GunGrenadeSelfEmpowerTrait", 2, "厄里斯形态"),
        ("GunManualReloadTrait", 3, "赫斯提亚形态"),
        ("GunLoadedGrenadeTrait", 4, "路西法形态"),
    ]),
]
CN_NUM = {1: "一", 2: "二", 3: "三", 4: "四"}
SPEAKER_CN = {
    "Nyx": "倪克斯", "Achilles": "阿喀琉斯", "Chaos": "卡俄斯", "Artemis": "阿尔忒弥斯",
    "Minotaur": "弥诺陶洛斯", "Zeus": "宙斯", "Zagreus": "扎格列欧斯", "Hades": "哈迪斯",
}


def clean_desc(s):
    s = re.sub(r"\{[^}]*\}", "", s)
    s = s.replace("\\n", " ")
    s = re.sub(r"\\Column\s*\d+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    # 去掉残留的反斜杠片段
    s = re.sub(r"\\[A-Za-z]+", "", s)
    return s.strip()


def cn_of(trait):
    m = re.search(
        r'Id\s*=\s*"' + re.escape(trait) + r'"\s*\n\s*DisplayName\s*=\s*"([^"]*)"'
        r'(?:\s*\n\s*Description\s*=\s*"((?:[^"\\]|\\.)*)")?',
        help_txt,
    )
    if not m:
        return "", ""
    return m.group(1), clean_desc(m.group(2) or "")


def block_of(trait):
    """正确取形态块：TraitName 所在行向上找到**同一缩进层级**的 { 开头。"""
    for i, l in enumerate(wlines):
        if 'TraitName = "%s"' % trait in l:
            indent = len(l) - len(l.lstrip("\t"))
            # 向上找缩进相同的 {
            start = None
            for k in range(i, max(0, i - 30), -1):
                ind = len(wlines[k]) - len(wlines[k].lstrip("\t"))
                if wlines[k].strip() == "{" and ind == indent:
                    start = k
                    break
                if wlines[k].strip() == "}" and ind == indent:
                    break
            if start is None:
                start = i
            depth = 0
            for j in range(start, min(start + 50, len(wlines))):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    return wlines[start: j + 1], start + 1
    return [], 0


entries = []
for short, wcn, items in MAP:
    for trait, idx, name in items:
        dn, desc = cn_of(trait)
        block, ln = block_of(trait)
        btxt = "\n".join(x for x in block if not x.strip().startswith("--"))

        costs_m = re.search(r"Costs\s*=\s*\{([^}]*)\}", btxt)
        costs = [c.strip() for c in costs_m.group(1).split(",") if c.strip()] if costs_m else []

        reqs = re.findall(r'RequiredTextLines\s*=\s*\{([^}]*)\}', btxt)
        events = []
        for r in reqs:
            for e in r.split(","):
                e = e.strip().strip('"')
                if e:
                    events.append(e)

        A = []
        A.append("【%s%d · %s「%s」】\n" % (short, idx, wcn, name))
        A.append("TraitName：%s" % trait)
        if dn and dn != name:
            A.append("官方显示名：%s" % dn)
        A.append("")

        cost_str = "、".join(costs) if costs else "3、3、3、3、3（默认）"

        if idx == 1:
            A.append("【解锁方式】")
            A.append("默认解锁 —— 这是%s的基础形态，一开始就能用。" % wcn)
            A.append("用泰坦之血逐级升级，每级花费 %s。" % cost_str)
        elif events:
            A.append("【解锁方式：隐藏形态，要先听对话】")
            A.append("")
            for ev in events:
                lines = dlg.get(ev) or []
                sp = ""
                for it in lines:
                    if it.get("speaker"):
                        sp = it["speaker"]
                        break
                sp_cn = SPEAKER_CN.get(sp, sp)
                A.append("要听 %s 说的这段话：" % sp_cn)
                for it in lines[:4]:
                    spk = SPEAKER_CN.get(it.get("speaker", ""), it.get("speaker") or "旁白")
                    A.append("  %s：%s" % (spk, it.get("text", "")[:110]))
                A.append("")
            A.append("听完之后，用泰坦之血在武器形态界面解锁（每级 %s）。" % cost_str)
            A.append("")
            A.append("提醒：隐藏形态还必须满足通用前置 ——")
            A.append("· 在承包商处买过「委托日志」")
            A.append("· 打开过武器形态界面")
            A.append("· 已解锁的武器形态总数 ≥ 5 个")
            A.append("· 至少通关过一次（回冥府大厅）")
        else:
            A.append("【解锁方式：普通形态，直接买】")
            A.append("")
            A.append("不需要任何对话前置，直接在武器形态界面（冥府大厅的武器架）")
            A.append("用泰坦之血解锁。每级花费：%s" % cost_str)
            A.append("")
            A.append("形态1 必须先投过至少 1 级泰坦之血，后面的形态才会出现在列表里。")

        if desc and len(desc) > 8:
            A.append("")
            A.append("【效果】%s" % desc[:500])

        A.append("")
        A.append("【代码依据】WeaponUpgradeData.lua:%d（%s第%d项）" % (ln, wcn, idx))

        aliases = list(dict.fromkeys([
            trait, name, name.replace("形态", ""),
            "%s%d" % (short, idx), "%s%s" % (short, CN_NUM[idx]),
            "%s%d是什么" % (short, idx), "%s%s是什么" % (short, CN_NUM[idx]),
            "%s的%s" % (short, name.replace("形态", "")),
            "%s%s" % (wcn, name), "%s第%d形态" % (wcn, idx),
            "%s%d怎么解锁" % (short, idx), "%s%s怎么解锁" % (short, CN_NUM[idx]),
            "%s怎么解锁" % name, "%s形态怎么开" % name.replace("形态", ""),
        ] + events))

        entries.append({
            "id": trait,
            "title": "%s%d = %s%s「%s」" % (short, idx, wcn, "第%s形态" % CN_NUM[idx], name),
            "kind": "武器形态",
            "game": "hades1",
            "weapon": wcn,
            "aliases": [a for a in aliases if a],
            "answer": "\n".join(A),
            "source": "Scripts/WeaponUpgradeData.lua:%d；Game/Text/zh-CN/HelpText.zh-CN.sjson（%s）" % (ln, trait),
        })

P = os.path.join(KB, "data", "aspects_full.json")
open(P, "w", encoding="utf-8").write(json.dumps(
    {"_readme": "六把武器 × 四形态完整解锁链（24 条），含 NPC 原话。", "entries": entries},
    ensure_ascii=False, indent=2))

print("[OK] %d 条" % len(entries))
# 校验：隐藏形态必须有钱数
for e in entries:
    if "隐藏形态" in e["answer"]:
        m = re.search(r"每级 ([\d、]+)", e["answer"])
        print("  %-30s 花费=%s" % (e["title"][:30], m.group(1) if m else "缺失!"))
