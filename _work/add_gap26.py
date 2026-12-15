# -*- coding: utf-8 -*-
"""补 1 条：冥府狗粮（CerberusTreat）——含「出现规律查不到」的清扫记录。"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

E = {
    "id": "h1_cerberus_treat",
    "title": "冥府狗粮 / 刻耳柏洛斯的零食（CerberusTreat）：已确认定义与查不到的规律",
    "kind": "社区常识",
    "game": "hades1",
    "aliases": ["狗粮", "冥府狗粮", "喂狗", "刻耳柏洛斯零食", "CerberusTreat",
                "HouseCerberusTreats01", "狗粮出现规律", "第四层狗粮",
                "冥河狗粮", "给狗吃的"],
    "answer": """【冥府狗粮（刻耳柏洛斯的零食）】

【能确认的定义】
标识符：`CerberusTreat`（Scripts/ConditionalItemData.lua:4013）
```lua
CerberusTreat    ActivateNames = { "HouseCerberusTreats01" },
```
即这个道具的激活条件是 `HouseCerberusTreats01`（冥府大厅里喂刻耳柏洛斯的那个互动）。

【「第四层（冥河 Styx）出现规律」——数据层查不到，如实说明扫过哪些文件】
· Scripts/LootData.lua —— 无任何 Cerberus 相关掉落条目
· Scripts/RoomData.lua —— 无
· Scripts/EncounterData.lua —— 无
· Scripts/Interactables.lua —— 无
· 全 hades1 Scripts 里同时含 `Cerberus` + `Treat/Food/Snack/Feed` 的，
  只有 ConditionalItemData.lua:4013 这一处
· 中文文本（Game/Text/zh-CN）里「狗粮 / 喂狗 / 投喂」**零命中** —— 官方没用这些说法，
  是玩家口语

结论：**出现规律/概率不是脚本资源里定义的东西**。要么在引擎侧的权重表，
要么就是纯随机。谁要是给一个"第 N 层必出 / X% 概率"，那不是从这份数据里来的。

【实用建议】
想确认规律，只能自己记录实局（第几层出、出了几次、总共跑了几次），
用统计去逼近；资料库这里给不出更准的。""",
    "source": ("Scripts/ConditionalItemData.lua:4013（CerberusTreat 的 ActivateNames = "
               "HouseCerberusTreats01）；扫过无结果的文件：LootData.lua / RoomData.lua / "
               "EncounterData.lua / Interactables.lua；Game/Text/zh-CN 全目录「狗粮/喂狗/投喂」0 命中"),
}

P = os.path.join(KB, "data", "hades1_gap26.json")
doc = {"_readme": "04:00 巡检补录：冥府狗粮 CerberusTreat，含查不到的部分的清扫记录。",
       "entries": [E]}
if os.path.exists(P):
    bak = P + ".bak-" + TS
    shutil.copy2(P, bak)
    print("旧文件备份:", os.path.basename(bak))
    old = json.loads(open(P, encoding="utf-8").read())
    have = {x["id"] for x in old.get("entries", [])}
    if E["id"] in have:
        old["entries"] = [E if x["id"] == E["id"] else x for x in old["entries"]]
    else:
        old["entries"].append(E)
    doc = old
json.dump(doc, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] 写入", os.path.basename(P), "| 条目", len(doc["entries"]))
for x in doc["entries"]:
    print("   - %-24s %s" % (x["id"], x["title"][:50]))
