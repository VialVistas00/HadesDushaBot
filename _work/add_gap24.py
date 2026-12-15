# -*- coding: utf-8 -*-
"""补 1 条：暗影之炬火特技的蓄力/冷却与攻速关系（bot 说"没拿到字段"，其实在 :187-192）。"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

E = {
    "id": "h2_torch_special",
    "title": "暗影之炬火（火炬）特技：蓄力时长与「吃不吃攻速」",
    "kind": "数值数据",
    "game": "hades2",
    "aliases": ["暗影之炬火", "火炬", "火炬特技", "火炬特技吃攻速吗",
                "连按特技吃不吃攻速", "Umbral Flames", "WeaponTorchSpecial",
                "火炬攻速", "火炬特技蓄力", "火炬形态"],
    "answer": """【暗影之炬火（Umbral Flames）特技：蓄力时长与「吃不吃攻速」】

【特技定义】Scripts/WeaponData_Torch.lua:173 `WeaponTorchSpecial`
· 蓄力阶段 `Wait = 0.925` 秒（`ChargeWeaponStages[1]`，:195-218）
· 耗蓝 `ManaCost = 25`
· Omega（蓄力）版一次出 2 个弹体：`NumProjectiles = 2`、`Projectile = "ProjectileTorchOrbitEx"`
· `HideChargeDuration = 0.4`

【吃不吃攻速？—— 吃，但只吃在蓄力阶段】
`WeaponTorchSpecial` 明确声明了（:187-192）：
```lua
SpeedPropertyChanges =
{
    {
        WeaponProperty = "ChargeTime",
    },
}
```
含义：**ChargeTime（蓄力时间）会被速度类加成修饰**。
所以「连按特技」的节奏会随攻速变快 —— 因为每次特技都要走完这个 0.925 秒的蓄力。

【关键区分：普攻和特技吃的是不同属性】
| 武器 | SpeedPropertyChanges 声明的属性 | 行号 |
|---|---|---|
| `WeaponTorch`（普通攻击） | **`Cooldown`** | :165-168 |
| `WeaponTorchSpecial`（特技） | **`ChargeTime`** | :187-192 |

也就是说：
· 普攻的「冷却」吃攻速
· 特技**没有独立冷却条被加速**，它吃攻速的方式是**缩短蓄力时间**

【另外一处冷却】
:72-73 `OutOfManaFunctionArgs = { Cooldown = 0.85 }` —— 这是**没蓝时的强制冷却**，
不是特技自身的冷却。

【依据】
Scripts/WeaponData_Torch.lua（266 行）：
· `WeaponTorch`（:4）—— SpeedPropertyChanges → Cooldown（:165-168）
· `WeaponTorchSpecial`（:173）—— SpeedPropertyChanges → ChargeTime（:187-192）
全文仅这两处 SpeedPropertyChanges，特技块内无 Cooldown 定义。""",
    "source": ("Scripts/WeaponData_Torch.lua:187-192（WeaponTorchSpecial 的 SpeedPropertyChanges → "
               "ChargeTime）；:195-218（ChargeWeaponStages，Wait=0.925/ManaCost=25/NumProjectiles=2）；"
               ":165-168（WeaponTorch 的 SpeedPropertyChanges → Cooldown）；"
               ":72-73（OutOfMana 的 Cooldown=0.85）"),
}

P = os.path.join(KB, "data", "hades2_gap24.json")
doc = {"_readme": "01:00 巡检补录：暗影之炬火特技的蓄力与攻速关系。带行号。",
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
    print("   - %-22s %s" % (x["id"], x["title"][:50]))
