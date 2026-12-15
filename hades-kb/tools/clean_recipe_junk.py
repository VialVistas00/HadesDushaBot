# -*- coding: utf-8 -*-
"""清理 recipe_lib.json 里的垃圾条目。

问题来源：gen_recipes.py 把 SJSON 的字段名（ObjectType / SkipFade / Slot ...）
误当成条目名收进来了。这些条目没有对应的游戏概念，检索时会挤掉真正的答案。

判据（同时满足才算垃圾）：
  1. title 是完全的 ASCII 标识符（没有空格、没有中文）
  2. title 里没有任何「可读词」特征：不含 Aspect/Upgrade/Boon/Trait/Shop/Item
     之类业务词，或者首字母小写（字段名通常小写开头）
  3. 没有中文别名、没有 conditions（真正的商品/成就都带条件）
"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

# 这些词出现在 ID 里，说明是真实业务条目，保留
KEEP_WORDS = re.compile(
    r"Aspect|Upgrade|Boon|Trait|Shop|Item|Reward|Bounty|Achievement|Familiar|"
    r"Gift|Keepsake|Weapon|Unlock|Purchase|Contract|Prophecy|Codex|Resource|"
    r"Cosmetic|Cosmetics|Music|Track|Encounter|WorldUpgrade|Card|Arcana|"
    r"MetaUpgrade|Shrine|Fated|Dust|Gem|Nectar|Ambrosia|Diamond|Titan|Blood",
    re.I,
)

IDENT = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def is_garbage(entry):
    title = entry.get("title") or ""
    if not IDENT.match(title):
        return False
    # 有中文别名 -> 不是垃圾
    aliases = entry.get("aliases") or []
    if any(re.search(r"[\u4e00-\u9fff]", a or "") for a in aliases):
        return False
    # 有可用条件 -> 不是垃圾
    conds = entry.get("conditions") or []
    if conds:
        return False
    # 含业务词 -> 保留
    if KEEP_WORDS.search(title):
        return False
    return True


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    removed = {}
    kept_total = {}

    for game in list(lib.keys()):
        items = lib[game]
        drop = [rid for rid, r in items.items() if is_garbage(r)]
        for rid in drop:
            del items[rid]
        removed[game] = len(drop)
        kept_total[game] = len(items)

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print("[OK] 清理完成")
    for g in removed:
        print(f"  {g}: 删除 {removed[g]} 条，保留 {kept_total[g]} 条")


if __name__ == "__main__":
    main()
