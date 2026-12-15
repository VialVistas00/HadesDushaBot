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

MAP = {
    "SwordWeapon": ("剑", "冥界之刃", [
        ("SwordBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("SwordCriticalParryTrait", 2, "涅墨西斯形态"),
        ("DislodgeAmmoTrait", 3, "波塞冬形态"),
        ("SwordConsecrationTrait", 4, "亚瑟形态"),
    ]),
    "SpearWeapon": ("矛", "永恒之矛", [
        ("SpearBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("SpearTeleportTrait", 2, "阿喀琉斯形态"),
        ("SpearWeaveTrait", 3, "哈迪斯形态"),
        ("SpearSpinTravel", 4, "关羽形态"),
    ]),
    "ShieldWeapon": ("盾", "混沌之盾", [
        ("ShieldBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("ShieldRushBonusProjectileTrait", 2, "卡俄斯形态"),
        ("ShieldTwoShieldTrait", 3, "宙斯形态"),
        ("ShieldLoadAmmoTrait", 4, "贝奥武夫形态"),
    ]),
    "BowWeapon": ("弓", "索心弓", [
        ("BowBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("BowMarkHomingTrait", 2, "喀戎形态"),
        ("BowLoadAmmoTrait", 3, "赫拉形态"),
        ("BowBondTrait", 4, "罗摩形态"),
    ]),
    "FistWeapon": ("拳", "双子之拳", [
        ("FistBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("FistVacuumTrait", 2, "塔罗斯形态"),
        ("FistWeaveTrait", 3, "得墨忒尔形态"),
        ("FistDetonateTrait", 4, "吉尔伽美什形态"),
    ]),
    "GunWeapon": ("炮", "狮鹫坚炮", [
        ("GunBaseUpgradeTrait", 1, "扎格列欧斯形态"),
        ("GunGrenadeSelfEmpowerTrait", 2, "厄里斯形态"),
        ("GunManualReloadTrait", 3, "赫斯提亚形态"),
        ("GunLoadedGrenadeTrait", 4, "路西法形态"),
    ]),
}
CN_NUM = {1: "一", 2: "二", 3: "三", 4: "四"}


def get_help(trait, field="Description"):
    m = re.search(r'Id\s*=\s*"' + re.escape(trait) + r'"\s*\n\s*DisplayName\s*=\s*"([^"]*)"(?:\s*\n\s*Description\s*=\s*"((?:[^"\\]|\\.)*)")?', help_txt)
    if not m:
        return "", ""
    dn = m.group(1)
    desc = m.group(2) or ""
    desc = re.sub(r"\{[^}]*\}", "", desc).replace("\\n", " ").strip()
    return dn, desc


def get_block(trait):
    """从 WeaponUpgradeData 取出该 Trait 对应的形态块（含 Costs / GameStateRequirements）。"""
    for i, l in enumerate(wlines):
        if 'TraitName = "%s"' % trait in l:
            # 往上找块开始，往下找块结束
            start = i
            while start > 0 and wlines[start].strip() != "{":
                start -= 1
            depth = 0
            end = start
            for j in range(start, min(start + 40, len(wlines))):
                depth += wlines[j].count("{") - wlines[j].count("}")
                if depth == 0:
                    end = j
                    break
            return wlines[start: end + 1]
    return []


entries = []
for w, (short, wcn, items) in MAP.items():
    for trait, idx, name in items:
        dn, desc = get_help(trait)
        block = get_block(trait)
        btxt = "\n".join(block)
        costs = re.search(r"Costs\s*=\s*\{([^}]*)\}", btxt)
        costs_s = ("{" + costs.group(1).strip() + "}") if costs else "未知"
        reqs = re.findall(r'RequiredTextLines\s*=\s*\{([^}]*)\}', btxt)

        unlock = ""
        if idx == 1:
            unlock = "默认解锁（该武器的基础形态，用泰坦之血升级）"
        elif reqs:
            unlock = "需要听过对话：" + "、".join(
                x.strip().strip('"') for r in reqs for x in r.split(",")
            )
        elif trait == "SwordCriticalParryTrait":
            unlock = "用泰坦之血在武器形态界面解锁（无对话前置）"
        else:
            unlock = "用泰坦之血在武器形态界面解锁"

        ans = "【%s%d = %s%s「%s」】\n\n" % (short, idx, wcn, "第%s形态" % CN_NUM[idx], name)
        ans += "TraitName：%s\n" % trait
        if dn and dn != name:
            ans += "官方显示名：%s\n" % dn
        ans += "\n【升级花费】泰坦之血 %s（最高 5 级）\n" % costs_s
        ans += "\n【解锁方式】%s\n" % unlock
        if desc and len(desc) > 8:
            ans += "\n【效果】%s\n" % desc[:600]

        aliases = list(dict.fromkeys([
            trait, name, name.replace("形态", ""),
            "%s%d" % (short, idx), "%s%s" % (short, CN_NUM[idx]),
            "%s%d是什么" % (short, idx), "%s%s是什么" % (short, CN_NUM[idx]),
            "%s%s" % (wcn, name), "%s第%d形态" % (wcn, idx),
            "%s怎么解锁" % name, "%s怎么开" % name,
        ]))

        entries.append({
            "id": "aspect_%s_%d" % (w, idx) if False else trait,
            "title": "%s%d = %s%s「%s」" % (short, idx, wcn, "第%s形态" % CN_NUM[idx], name),
            "kind": "武器形态",
            "game": "hades1",
            "weapon": wcn,
            "aliases": aliases,
            "answer": ans,
            "source": "Scripts/WeaponUpgradeData.lua（%s）；Game/Text/zh-CN/HelpText.zh-CN.sjson（%s）" % (w, trait),
        })

out = {"_readme": "六把武器 × 四形态全量条目（24 条）。序号以 WeaponUpgradeData.lua 数组顺序为准。", "entries": entries}
P = os.path.join(KB, "data", "aspects_full.json")
open(P, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))
print("[OK] 写出 %s，共 %d 条" % (os.path.basename(P), len(entries)))
for e in entries[:6]:
    print("  %s" % e["title"])
