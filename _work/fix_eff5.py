# -*- coding: utf-8 -*-
"""v5 最终版：用官方中文名（HelpText KeywordText）重写 24 条【效果】段。
— 图标译词、清空格、清残留标点
— 盾2/盾3 额外附加招式说明（纯引用源码 Description，不自造）
基线始终取最初备份 bak-effdesc-20261126-211135，可重复执行。
"""
import sys, io, os, re, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
HELP = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN", "HelpText.zh-CN.sjson")
TARGET = os.path.join(KB, "data", "aspects_full.json")
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

# 官方中文名（HelpText KeywordText，行号见 kwall.py 输出）
KW = {
    "Attack": "普通攻击", "Special": "特殊攻击", "Cast": "投弹", "Crit": "暴击",
    "Dash": "冲刺", "BlinkStrike": "冲刺攻击", "BlinkSpecial": "冲刺上勾拳",
    "Tackle": "奔牛冲撞", "Spin": "横扫攻击", "ManualReload": "装弹",
    "Ammo": "血石", "LoadAmmo": "装填",
    "ZeusAspect": "风暴之盾", "BeowulfAspect": "奈格灵之盾",
    "BeowulfTackle": "巨龙怒袭", "ArthurAspect": "王者之圣剑",
    "AchillesAspect": "冲锋陷阵", "HadesAspect": "神罚攻击",
    "GuanYuAspect": "冷艳锯", "RamaAspect": "天神之弓沙兰迦",
    "RamaSpecial": "同甘共苦", "TalosAspect": "磁力勾拳",
    "GilgameshAspect": "恩奇都之爪", "GilgameshSpecial": "致残",
    "LuciferAspect": "伊甸之火", "LuciferSpecial": "地狱烈焰",
    "AphroditeSecondaryTrait": "爱神特攻", "MaxHealth": "生命上限",
}
TIP = {
    "TooltipDamage": "伤害", "TooltipDamageIncrease": "伤害加成",
    "TooltipDamageReduction": "伤害减免", "TooltipDamageTaken": "承受伤害",
    "TooltipDamageTransfer": "伤害转移", "TooltipPullDamage": "拉动伤害",
    "TooltipProjectiles": "投盾数目", "BaseProjectiles": "基础弹数",
    "TooltipAmmo": "血石数量", "TooltipSpeed": "速度",
    "TooltipDuration": "持续时间", "TooltipHits": "打击次数",
    "TooltipChance": "几率", "TooltipPercentChance": "百分比几率",
    "TooltipCritChance": "暴击几率", "TooltipHealthCurse": "生命上限惩罚",
}
ICON = {
    "Ammo": "血石", "HealthDown_Small": "生命上限", "HealthRestoreHome": "生命回复",
    "HealthUp_Small": "", "RightArrow": "→", "Bullet": "",
}
NOTE = "〔〕内为游戏内实际数值，随形态等级（1~5 级）变化；源码此处是变量占位符，没有固定数字。"
CJK = r"[\u4e00-\u9fa5〔〕]"

# 盾2/盾3 追加招式说明（纯引用 HelpText KeywordText 原文）
EXTRA = {
    "ShieldRushBonusProjectileTrait":
        "补充：「奔牛冲撞」是盾的冲撞技能（按住方向再释放的滑铲攻击）；"
        "卡俄斯形态让冲撞之后的下一次特殊攻击变成多发盾牌。",
    "ShieldTwoShieldTrait":
        "补充：招式「风暴之盾」= 特殊攻击频繁对周围造成伤害，收到指令后返回；"
        "返回之前普通攻击不会被禁用。",
}
SOURCE_EXTRA = {
    "ShieldRushBonusProjectileTrait": "Game/Text/zh-CN/HelpText.zh-CN.sjson:3966（Tackle = 奔牛冲撞）",
    "ShieldTwoShieldTrait": "Game/Text/zh-CN/HelpText.zh-CN.sjson:4108（ZeusAspect = 风暴之盾）",
}


def blk(lines, trait, field):
    for i, ln in enumerate(lines):
        if re.match(r'\s*Id\s*=\s*"' + re.escape(trait) + r'"\s*$', ln):
            j = i
            while j < len(lines) and not lines[j].strip().startswith("}"):
                m = re.search(field + r'\s*=\s*"((?:[^"\\]|\\.)*)"', lines[j])
                if m:
                    return m.group(1), j + 1
                j += 1
    return None, 0


def clean(s):
    if not s:
        return ""
    s = re.split(r"\{#ItalicFormatDark\}", s)[0]
    s = re.sub(r"\{\$Keywords\.([A-Za-z0-9_]+)\}", lambda m: KW.get(m.group(1), m.group(1)), s)
    s = re.sub(r"\{\$HeroData\.[A-Za-z0-9_.]+\}", "〔阈值〕", s)
    s = re.sub(r"\{\$TooltipData\.([A-Za-z0-9_]+)(?::[A-Za-z]+)?\}",
               lambda m: "〔%s〕" % TIP.get(m.group(1), m.group(1)), s)
    s = re.sub(r"\{!Icons\.([A-Za-z0-9_]+)\}", lambda m: ICON.get(m.group(1), ""), s)
    s = re.sub(r"\\Column\s*\d+", " ", s)
    s = re.sub(r"\{#[A-Za-z0-9_]+\}", "", s)
    s = re.sub(r"\{[^{}]*\}", "", s)
    s = s.replace("\\n", " ").replace("\\t", " ").replace('\\"', '"')
    s = re.sub(r"(?<=%s)\s+" % CJK, "", s)
    s = re.sub(r"\s+(?=%s)" % CJK, "", s)
    s = re.sub(r"[ \t]+", " ", s)
    s = s.replace(": ", "：").replace(" :", "：")
    s = re.sub(r"：\s*\+", "：+", s)
    s = re.sub(r"\.\s*$", "", s)
    s = re.sub(r"[.．]\s*([，。；])", r"\1", s)
    s = re.sub(r"([，。；])\1+", r"\1", s)
    s = s.strip(" ，,；;.。")
    return s.strip()


lines = open(HELP, encoding="utf-8", errors="ignore").read().split("\n")
BASE = os.path.join(KB, "data", "aspects_full.json.bak-effdesc-20261126-211135")
src = BASE if os.path.exists(BASE) else TARGET
print("基线:", os.path.basename(src))
doc = json.loads(open(src, encoding="utf-8").read())

changed = 0
out = []
for e in doc["entries"]:
    t = e["id"]
    desc, dline = blk(lines, t, "Description")
    c = clean(desc)
    if not c:
        out.append((t, "(无描述)"))
        continue
    parts = ["【效果】" + c]
    if t in EXTRA:
        parts.append(EXTRA[t])
    parts.append(NOTE)
    body = "\n".join(parts)
    ans = e.get("answer", "")
    m = re.search(r"【效果】([\s\S]*?)(?=\n【|$)", ans)
    ans = (ans[:m.start()] + body + "\n" + ans[m.end():]) if m else (ans.rstrip() + "\n\n" + body)
    ans = re.sub(r"\n{3,}", "\n\n", ans).strip() + "\n"
    e["answer"] = ans
    dn, dnline = blk(lines, t, "DisplayName")
    wl = re.search(r"WeaponUpgradeData\.lua:(\d+)", e.get("source", "") or "")
    src_s = ("Scripts/WeaponUpgradeData.lua:%s（该形态条目）；"
             "Game/Text/zh-CN/HelpText.zh-CN.sjson:%d（DisplayName）、:%d（Description）"
             % (wl.group(1) if wl else "?", dnline, dline))
    if t in SOURCE_EXTRA:
        src_s += "；" + SOURCE_EXTRA[t]
    e["source"] = src_s
    changed += 1
    out.append((t, c))

print("改写:", changed, "/ 24")
print("=" * 84)
for t, c in out:
    print("%-32s %s" % (t, c))
print("=" * 84)

bak = TARGET + ".bak-effdesc5-" + TS
if os.path.exists(TARGET):
    shutil.copy2(TARGET, bak)
    print("备份:", os.path.basename(bak))
with open(TARGET, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print("[OK] 写回", TARGET)
