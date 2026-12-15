# -*- coding: utf-8 -*-
"""修正 recipe_lib.json 里的武器名，使其与游戏官方中文名一致。

原 gen_recipes.py 写的是：
  冥河之剑 / 埃癸斯之盾 / 月石之弓 / 马尔丰之拳 / 伊格尼斯炮
游戏 zh-CN 文本里的真实名字是：
  冥界之刃 / 混沌之盾 / 索心弓 / 双子之拳 / 狮鹫坚炮

同时把裸 ID 做标题的条目（BaseStaffAspect2 等）尝试补上中文名。
"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

# 错误名 -> 正确名
FIX = {
    "冥河之剑": "冥界之刃",
    "埃癸斯之盾": "混沌之盾",
    "月石之弓": "索心弓",
    "马尔丰之拳": "双子之拳",
    "伊格尼斯炮": "狮鹫坚炮",
    "马尔丰": "玛尔封",
    "伊格尼斯": "伊格瑞菲",
    "月杖": "月石法杖",
}


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    changed = 0
    bare = []

    for game, items in lib.items():
        for rid, r in items.items():
            w = r.get("weapon")
            if w and w in FIX:
                r["weapon"] = FIX[w]
                changed += 1
            # 标题是裸 ID 的
            t = r.get("title") or ""
            if t and re.fullmatch(r"[A-Za-z0-9_]+", t):
                bare.append((game, rid, t))

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 修正 weapon 字段 {changed} 处")
    print(f"[!] 标题仍是裸 ID 的条目 {len(bare)} 条：")
    for g, rid, t in bare[:25]:
        print(f"    {g} {rid} -> title={t}")


if __name__ == "__main__":
    main()
