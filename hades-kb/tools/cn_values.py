# -*- coding: utf-8 -*-
"""把数值条目的英文键翻译成中文，并补充别名。"""
import json
import os
import re

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(KB, "index", "recipe_lib.json")

# 数值键 -> 中文
KEY_CN = {
    "RareBonus": "稀有", "EpicBonus": "史诗", "LegendaryBonus": "传说",
    "HeroicBonus": "英雄", "CommonBonus": "普通",
    "BaseValue": "基础值", "BaseMin": "最小", "BaseMax": "最大",
    "Value": "数值", "Multiplier": "倍率", "Amount": "数量",
}

# 条目 -> 额外别名
EXTRA_ALIASES = {
    "val_TemporaryBoonRarityTrait": [
        "纱线", "稀有度加成", "纱线加成", "阿里阿德涅", "Ariadne", "yarn",
        "稀有度提升多少", "纱线具体数值",
    ],
    "val_SuperTemporaryBoonRarityTrait": [
        "仙酒稀有度", "强化纱线", "Nectar稀有度",
    ],
    "val_ChaosBlessingBoonRarityTrait": [
        "混沌祝福稀有度", "Chaos稀有度",
    ],
}


def cn_value_line(line):
    """把「稀有度加成：RareBonus = 1，EpicBonus = 0.25」翻成中文。"""
    def rep(m):
        k = m.group(1)
        v = m.group(2)
        return f"{KEY_CN.get(k, k)} {v}"

    new = re.sub(r"(\w+)\s*=\s*([\d.]+)", rep, line)
    # 把 1 显示成 100%
    new = re.sub(r"(稀有|史诗|传说|英雄|普通)\s+1(?![.\d])", r"\1 +100%", new)
    new = re.sub(r"(稀有|史诗|传说|英雄|普通)\s+(0\.\d+)", lambda m: f"{m.group(1)} +{float(m.group(2))*100:.0f}%", new)
    return new


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())
    n = 0
    al = 0

    for g in lib:
        for rid, r in lib[g].items():
            if r.get("kind") != "数值数据":
                continue

            ans = r.get("answer") or ""
            if ans and "Bonus" in ans:
                lines = []
                for line in ans.split("\n"):
                    if "Bonus" in line or "Multiplier" in line:
                        line = cn_value_line(line)
                    lines.append(line)
                r["answer"] = "\n".join(lines)
                n += 1

            extra = EXTRA_ALIASES.get(rid)
            if extra:
                cur = r.get("aliases") or []
                for a in extra:
                    if a not in cur:
                        cur.append(a)
                        al += 1
                r["aliases"] = cur

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 数值翻译 {n} 条")
    print(f"[OK] 补别名 {al} 个")


if __name__ == "__main__":
    main()
