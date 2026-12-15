# -*- coding: utf-8 -*-
"""补 1 条：女巫之杖（杖1）普通攻击四段伤害（bot 18:48 说"按标识符取不到那段数字"）。"""
import sys, io, os, json, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
KB = r"D:\hades-kb"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

E = {
    "id": "h2_staff_attack",
    "title": "女巫之杖（杖1）普通攻击：四段连击伤害数值",
    "kind": "数值数据",
    "game": "hades2",
    "aliases": ["杖1攻击", "杖1攻击数值", "女巫之杖攻击", "杖普攻伤害", "杖攻击伤害",
                "杖1普攻", "WeaponStaffSwing", "WeaponStaffSwing5", "ProjectileStaffSwing1",
                "杖平A伤害", "杖三段", "杖攻击EX"],
    "answer": """【女巫之杖（杖1）普通攻击：四段连击伤害】

【四段伤害表】
| 段 | 武器条目（PlayerWeapons.sjson） | 行号 | 弹体（PlayerProjectiles.sjson） | 伤害 |
|---|---|---|---|---|
| 第 1 段 | `WeaponStaffSwing` | :742 | `ProjectileStaffSwing1` | **20** |
| 第 2 段 | `WeaponStaffSwing2` | :824 | `ProjectileStaffSwing2` | **25** |
| 第 3 段 | `WeaponStaffSwing3` | :911 | `ProjectileStaffSwing3` | **60**（范围 240）|
| 第 4 段（攻击 EX）| `WeaponStaffSwing5` | :998 | `ProjectileSwing5` | **160 × 2 发** |

【弹体细节】Game/Projectiles/PlayerProjectiles.sjson
· `ProjectileStaffSwing1`（:1048）`Type = STRAIGHT`、`Range 430`、**`Damage = 20`**
· `ProjectileStaffSwing2`（:1112）`InheritFrom = ProjectileStaffSwing1`、**`Damage = 25`**
· `ProjectileStaffSwing3`（:1168）`InheritFrom = ProjectileStaffSwing1`、**`Damage = 60`**、
  `DamageRadius = 240`（ScaleX 1.0 / ScaleY 0.5）、`Range 100`
· `ProjectileSwing5`（:1269）`Type = STRAIGHT`、`Range 1080`、**`Damage = 160`**

【关于第 4 段的两发】
`WeaponStaffSwing5` 在 PlayerWeapons.sjson:1022 声明了 `NumProjectiles = 2`
（间隔 `ProjectileIntervalStart = 0.01`），即一次放出 2 个各 160 伤害的弹体。

【说明】
以上是**地面四段连击**的伤害。冲刺攻击另有 `WeaponStaffDash`
（Scripts/WeaponData_Staff.lua:315），不在本条目范围内。

这些数字都在 sjson 的弹体定义里，不在 `WeaponData_Staff.lua` ——
后者（:4 `WeaponStaffSwing`）只挂 `InheritFrom = { "BaseUnlockableWeapon" }` 和动画，
没有 Damage 字段。找数值要去 `Game/Weapons/PlayerWeapons.sjson` 拿到 Projectile 名，
再去 `Game/Projectiles/PlayerProjectiles.sjson` 查那个弹体的 `Damage`。""",
    "source": ("Game/Weapons/PlayerWeapons.sjson:742（WeaponStaffSwing→ProjectileStaffSwing1）、"
               ":824（Swing2）、:911（Swing3）、:998（Swing5，NumProjectiles=2，:1022）；"
               "Game/Projectiles/PlayerProjectiles.sjson:1048（Damage=20）、"
               ":1112（Damage=25）、:1168（Damage=60，DamageRadius=240）、"
               ":1269（Damage=160，Range=1080）；"
               "Scripts/WeaponData_Staff.lua:4（WeaponStaffSwing 无 Damage 字段）"),
}

P = os.path.join(KB, "data", "hades2_gap25.json")
doc = {"_readme": "03:00 巡检补录：女巫之杖普通攻击四段伤害。带行号。", "entries": [E]}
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
