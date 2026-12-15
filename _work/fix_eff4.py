# -*- coding: utf-8 -*-
"""v4：图标译词 + 中文空格清理 + 残留标点清理，重写 24 条【效果】段。"""
import sys, io, os, re, json, shutil, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
HELP = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN", "HelpText.zh-CN.sjson")
TARGET = os.path.join(KB, "data", "aspects_full.json")
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

KW = {
    "Attack": "攻击", "Special": "特殊", "Cast": "投掷", "Crit": "暴击",
    "Dash": "冲刺", "BlinkStrike": "冲刺攻击", "BlinkSpecial": "冲刺特殊",
    "Tackle": "冲撞", "Spin": "旋转横扫", "ManualReload": "装填",
    "Ammo": "血石", "LoadAmmo": "装填血石",
    "ZeusAspect": "宙斯形态的特殊（回旋盘）",
    "BeowulfAspect": "贝奥武夫形态的特殊", "BeowulfTackle": "贝奥武夫形态的冲撞",
    "ArthurAspect": "亚瑟形态", "AchillesAspect": "阿喀琉斯形态",
    "HadesAspect": "哈迪斯形态", "GuanYuAspect": "关羽形态",
    "RamaAspect": "罗摩形态", "RamaSpecial": "罗摩形态的特殊",
    "TalosAspect": "塔罗斯形态", "GilgameshAspect": "吉尔伽美什形态",
    "GilgameshSpecial": "撕裂（GilgameshSpecial 效果）",
    "LuciferAspect": "路西法形态", "LuciferSpecial": "路西法形态的特殊",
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
# HealthUp_Small 紧跟在 "+50" 后面，前面已写明"生命上限"，重复故删空
ICON = {
    "Ammo": "血石", "HealthDown_Small": "生命上限", "HealthRestoreHome": "生命回复",
    "HealthUp_Small": "", "RightArrow": "→", "Bullet": "",
}
NOTE = "〔〕内为游戏内实际数值，随形态等级（1~5 级）变化；源码此处是变量占位符，没有固定数字。"
CJK = r"[\u4e00-\u9fa5〔〕]"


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
baks = sorted(f for f in os.listdir(os.path.join(KB, "data"))
              if f.startswith("aspects_full.json.bak-effdesc-") and "effdesc2" not in f and "effdesc3" not in f)
src = os.path.join(KB, "data", baks[-1])
print("基线:", baks[-1])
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
    ans = e.get("answer", "")
    body = "【效果】%s\n%s" % (c, NOTE)
    m = re.search(r"【效果】([\s\S]*?)(?=\n【|$)", ans)
    ans = (ans[:m.start()] + body + "\n" + ans[m.end():]) if m else (ans.rstrip() + "\n\n" + body)
    ans = re.sub(r"\n{3,}", "\n\n", ans).strip() + "\n"
    e["answer"] = ans
    dn, dnline = blk(lines, t, "DisplayName")
    wl = re.search(r"WeaponUpgradeData\.lua:(\d+)", e.get("source", "") or "")
    e["source"] = ("Scripts/WeaponUpgradeData.lua:%s（该形态条目）；"
                   "Game/Text/zh-CN/HelpText.zh-CN.sjson:%d（DisplayName）、:%d（Description）"
                   % (wl.group(1) if wl else "?", dnline, dline))
    changed += 1
    out.append((t, c))

print("改写:", changed, "/ 24")
print("=" * 80)
for t, c in out:
    print("%-32s %s" % (t, c))
print("=" * 80)

bak = TARGET + ".bak-effdesc4-" + TS
if os.path.exists(TARGET):
    shutil.copy2(TARGET, bak)
    print("备份:", os.path.basename(bak))
with open(TARGET, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print("[OK] 写回")
