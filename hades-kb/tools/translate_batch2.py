# -*- coding: utf-8 -*-
"""补充第二批字段翻译 + 清理无意义条目。"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

TRANSLATE2 = {
    "RequiredSlottedTrait": "必须装备了这个信物/辅助",
    "RequiredMinWeaponUpgrades": "本局锤子升级数必须 ≥",
    "RequiredFalseBiome": "必须【不在】这个区域",
    "RequiredBiome": "必须在这个区域",
    "RequiredRooms": "必须是这些房间之一",
    "RequiredFalseRooms": "必须【不是】这些房间",
    "RequiredScreenViewedFalse": "必须【没打开过】这个界面",
    "RequiredScreenViewed": "必须打开过这个界面",
    "RequiredAnyScreenViewed": "这些界面打开过任意一个即可",
    "RequiredFalseCosmeticsAdded": "这些装饰必须【未添加】",
    "RequiredMinLastStands": "死亡 defiance 次数必须 ≥",
    "RequiredSeenRoomsThisRun": "本局必须到过这些房间",
    "RequiredAnyTextLinesThisRun": "本局听过下列任意一条即可",
}

# 无意义条目：标题就是 SJSON 字段名
JUNK_TITLES = {
    "ResourceName", "ResourceCost", "ObjectType", "SkipFade", "RotateOnly",
    "DeathAreaFocusId", "Slot", "ToggleCollision", "IndependentToggle",
    "Removable", "DistanceTriggers", "TriggerGroup", "Skip", "ShortTotal",
    "HouseContractorTable02", "RoomName", "Name", "Id", "InheritFrom",
}


def humanize(v):
    v = v.strip()
    if v.startswith("Cosmetic_"):
        return v[len("Cosmetic_"):]
    return v


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    total = 0
    removed = 0

    for g in list(lib.keys()):
        for rid in list(lib[g].keys()):
            r = lib[g][rid]
            title = (r.get("title") or "").strip()

            # 1) 删掉纯字段名条目
            if title in JUNK_TITLES:
                del lib[g][rid]
                removed += 1
                continue

            # 2) 第二批翻译
            flat = r.get("flat")
            if not isinstance(flat, list):
                continue
            out = []
            for line in flat:
                if not isinstance(line, str):
                    out.append(line)
                    continue
                m = re.match(r'^(\s*)(?:▸|·)?\s*([A-Z][A-Za-z0-9_]*)\s*:\s*(.+)$', line)
                if m and m.group(2) in TRANSLATE2:
                    indent, field, value = m.group(1), m.group(2), m.group(3)
                    vals = "、".join(humanize(x) for x in value.split(",") if x.strip())
                    out.append(f"{indent}▸ {TRANSLATE2[field]}：{vals}")
                    total += 1
                else:
                    out.append(line)
            r["flat"] = out

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 第二批翻译 {total} 处")
    print(f"[OK] 删除无意义条目 {removed} 条")
    for g in ("hades1", "hades2"):
        print(f"  {g}: {len(lib.get(g, {}))} 条")


if __name__ == "__main__":
    main()
