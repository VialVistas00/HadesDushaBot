# -*- coding: utf-8 -*-
"""修补 data/aspect_map.json：
1) aspect_shield2 / aspect_shield3 补【解锁方式】（源码 Costs 实测）
2) 盾3 效果里的"回旋盘"纠正为官方招式名「风暴之盾」(HelpText:4108)
3) 补问法变体别名（"第二个盾形态" 这类此前查不到）
4) source 补全 Costs 与行号
"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\data\aspect_map.json"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

A2 = """【盾2 = 混沌之盾第二形态「卡俄斯形态」】

英文：Aspect of Chaos
TraitName：ShieldRushBonusProjectileTrait

【效果】
使用「奔牛冲撞」（Tackle）技能后，你的下一个「特殊攻击」会投射多个盾牌。
简单说就是冲撞之后接特殊，盾牌会连发。

【解锁方式：普通形态，直接买】
不需要任何对话前置 —— 直接在武器形态界面（冥府大厅的武器架）用泰坦之血解锁。
每级花费：1、2、3、4、5
注意：形态1 要先投过至少 1 级泰坦之血，后面的形态才会出现在列表里。

【为什么叫卡俄斯】
卡俄斯是原初之神，盾的第二个形态以他命名。

【容易搞混的地方】
盾2 是卡俄斯形态，盾3 是宙斯形态。
而上锁条件是卡俄斯揭示贝奥武夫形态（盾4），两者不是一回事。"""

A3 = """【盾3 = 混沌之盾第三形态「宙斯形态」】

英文：Aspect of Zeus
TraitName：ShieldTwoShieldTrait

【效果】
「特殊攻击」替换成招式「风暴之盾」（ZeusAspect）：
风暴之盾会频繁对周围造成伤害，收到指令后返回；返回之前普通攻击不会被禁用。

【解锁方式：普通形态，直接买】
不需要任何对话前置 —— 直接在武器形态界面（冥府大厅的武器架）用泰坦之血解锁。
每级花费：2、2、3、4、5
注意：形态1 要先投过至少 1 级泰坦之血，后面的形态才会出现在列表里。

【容易搞混的地方】
盾2 是卡俄斯形态，盾3 是宙斯形态。
这两个最容易记反 —— 记法：
· 卡俄斯是「原初」，对应早一档的盾2
· 宙斯是「天空之王」，对应盾3"""

S2 = ("Scripts/WeaponUpgradeData.lua:208-217（ShieldWeapon 第 2 项，"
      "TraitName = ShieldRushBonusProjectileTrait，Costs = {1,2,3,4,5}，"
      "Image = Codex_Portrait_ShieldAlt01）；"
      "Game/Text/zh-CN/HelpText.zh-CN.sjson:2973（DisplayName = 卡俄斯形态）；"
      "HelpText.zh-CN.sjson:3966（Tackle = 奔牛冲撞）")
S3 = ("Scripts/WeaponUpgradeData.lua:218-227（ShieldWeapon 第 3 项，"
      "TraitName = ShieldTwoShieldTrait，Costs = {2,2,3,4,5}，"
      "Image = Codex_Portrait_ShieldAlt02）；"
      "Game/Text/zh-CN/HelpText.zh-CN.sjson:2958（DisplayName = 宙斯形态）；"
      "HelpText.zh-CN.sjson:4108（ZeusAspect = 风暴之盾）")

AL2 = ["盾2", "盾二", "盾2是什么", "盾的第二个形态", "第二个盾形态", "盾第二个形态",
       "第2个盾形态", "盾的2形态", "混沌之盾2", "混沌之盾第二形态", "混沌之盾第2形态",
       "卡俄斯形态", "Chaos形态", "Aspect of Chaos",
       "盾2怎么解锁", "盾2效果", "ShieldRushBonusProjectileTrait"]
AL3 = ["盾3", "盾三", "盾3是什么", "盾的第三个形态", "第三个盾形态", "盾第三个形态",
       "第3个盾形态", "盾的3形态", "混沌之盾3", "混沌之盾第三形态", "混沌之盾第3形态",
       "宙斯形态", "Zeus形态", "Aspect of Zeus",
       "盾3怎么解锁", "盾3效果", "ShieldTwoShieldTrait"]

doc = json.loads(open(P, encoding="utf-8").read())
n = 0
for e in doc["entries"]:
    if e["id"] == "aspect_shield2":
        e["answer"] = A2
        e["source"] = S2
        e["aliases"] = AL2
        n += 1
        print("[改] aspect_shield2  aliases=%d  answer=%d 字" % (len(AL2), len(A2)))
    elif e["id"] == "aspect_shield3":
        e["answer"] = A3
        e["source"] = S3
        e["aliases"] = AL3
        n += 1
        print("[改] aspect_shield3  aliases=%d  answer=%d 字" % (len(AL3), len(A3)))
    elif e["id"] == "aspect_map_all":
        a = e.get("answer", "")
        if "回旋" in a:
            e["answer"] = a.replace("回旋", "风暴之盾")
            print("[改] aspect_map_all 出现'回旋'，已替换")

if n:
    bak = P + ".bak-shieldfix-" + TS
    shutil.copy2(P, bak)
    print("备份:", os.path.basename(bak))
    with open(P, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print("[OK] 写回", P)
else:
    print("[!] 未匹配到条目")
