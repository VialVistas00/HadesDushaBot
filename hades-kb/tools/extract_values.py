# -*- coding: utf-8 -*-
"""从 TraitData.lua / ConsumableData.lua 提取「纯数值类」条目，补进配方库。

背景（2026-11-26 实测）：
  玩家问「阿里阿德涅的纱线对稀有度加成具体是多少」
  机器人回答「原文里没写」—— 但数据明明在 TraitData.lua:20083：
      RarityBonus = { RareBonus = 1, EpicBonus = 0.25, LegendaryBonus = 0.1 }

根因：gen_recipes.py 只从 GameStateRequirements 抽取，
      纯数值条目（没有解锁条件）全被漏掉了。

本脚本补这批：
  - RarityBonus（稀有度加成）
  - Cost（花费）
  - RemainingUses（可用次数）
  - Multiplier / Value（数值倍数）
"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

SD1 = os.path.join(KB, "raw", "hades1", "Scripts")
SD2 = os.path.join(KB, "raw", "hades2", "Scripts")
TXT1 = os.path.join(KB, "raw", "hades1", "Game", "Text", "zh-CN")
TXT2 = os.path.join(KB, "raw", "hades2", "Game", "Text", "zh-CN")

# 要抓的数值字段
VALUE_FIELDS = [
    "RarityBonus", "Cost", "RemainingUses", "Multiplier",
    "MaxUpgradeLevel", "Costs", "Value",
]

# 中文名索引
def build_names():
    idx = {}
    for txt_dir in (TXT1, TXT2):
        if not os.path.isdir(txt_dir):
            continue
        for fn in os.listdir(txt_dir):
            if not fn.endswith(".sjson"):
                continue
            c = open(os.path.join(txt_dir, fn), encoding="utf-8", errors="ignore").read()
            for m in re.finditer(
                r'Id\s*=\s*"([^"]+)"((?:(?!\n\s*\{)[\s\S]){0,1200}?)DisplayName\s*=\s*"([^"]+)"', c
            ):
                rid, dn = m.group(1), m.group(3)
                if "{" in dn and "$" in dn:
                    continue
                if rid not in idx:
                    idx[rid] = dn
    return idx


def parse_trait_block(text, name, start):
    """截取一个 Trait 的完整定义块（按花括号配平）。"""
    i = start
    depth = 0
    began = False
    buf = []
    for line in text[start:].split("\n"):
        buf.append(line)
        depth += line.count("{") - line.count("}")
        if "{" in line:
            began = True
        if began and depth <= 0:
            break
    return "\n".join(buf)


def extract_values(block):
    """从一个块里抽出关键数值字段，返回可读字符串列表。"""
    out = []

    m = re.search(r"RarityBonus\s*=\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", block, re.S)
    if m:
        inner = m.group(1)
        parts = []
        for k, v in re.findall(r"(\w+)\s*=\s*([\d.]+)", inner):
            parts.append(f"{k} = {v}")
        if parts:
            out.append("稀有度加成：" + "，".join(parts))

    m = re.search(r"^\s*Cost\s*=\s*\{([^}]*)\}", block, re.M | re.S)
    if m:
        inner = re.sub(r"\s+", " ", m.group(1)).strip()
        if inner:
            out.append(f"花费：{inner}")

    m = re.search(r"^\s*RemainingUses\s*=\s*(\d+)", block, re.M)
    if m:
        out.append(f"可用次数：{m.group(1)}")

    m = re.search(r"^\s*MaxUpgradeLevel\s*=\s*(\d+)", block, re.M)
    if m:
        out.append(f"最大升级等级：{m.group(1)}")

    return out


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    names = build_names()

    added = {}
    for game, sd in (("hades1", SD1), ("hades2", SD2)):
        if not os.path.isdir(sd):
            continue
        added[game] = 0
        for fn in sorted(os.listdir(sd)):
            if not fn.endswith(".lua"):
                continue
            if "Trait" not in fn and "Consumable" not in fn and "Loot" not in fn:
                continue
            p = os.path.join(sd, fn)
            try:
                text = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            lines = text.split("\n")

            for i, line in enumerate(lines):
                m = re.match(r"^\t([A-Za-z0-9_]+)\s*=\s*$", line)
                if not m:
                    continue
                name = m.group(1)
                block = parse_trait_block(text, name, sum(len(x) + 1 for x in lines[:i]))
                vals = extract_values(block)
                if not vals:
                    continue

                cn = names.get(name)
                if not cn:
                    continue

                # 已经有人工完整答案的跳过
                lib.setdefault(game, {})
                if name in lib[game] and lib[game][name].get("answer"):
                    continue

                key = f"val_{name}"
                if key in lib[game]:
                    continue

                lib[game][key] = {
                    "id": key,
                    "title": cn,
                    "kind": "数值数据",
                    "aliases": [name, cn],
                    "answer": cn + "：\n" + "\n".join("· " + v for v in vals),
                    "source": f"Scripts/{fn}: {name}",
                    "weapon": None,
                    "conditions": [],
                    "flat": [],
                    "depth": 0,
                }
                added[game] += 1

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print("[OK] 数值条目已补充")
    for g in added:
        print(f"  {g}: +{added[g]} 条，共 {len(lib.get(g, {}))} 条")


if __name__ == "__main__":
    main()
