# -*- coding: utf-8 -*-
"""把 data/ 下所有 *.json 知识文件合并进 recipe_lib.json。

支持的文件格式：
  { "entries": [ {id, title, aliases, answer, source, game}, ... ] }

新增条目会放进各自声明的 kind（缺省 "社区常识"）。
每次运行会先清掉旧的同类条目，避免重复堆积。
"""
import json
import os
import glob

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(KB, "data")
LIB = os.path.join(KB, "index", "recipe_lib.json")

# 这些 kind 完全由 data/*.json 提供，合并前先清空
MANAGED_KINDS = {"社区常识", "好感事件", "路线解锁", "系统机制", "武器形态", "数值数据"}


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())

    # 清掉上一次合并的条目
    removed = 0
    for g in list(lib.keys()):
        for rid in [k for k, v in lib[g].items() if v.get("kind") in MANAGED_KINDS]:
            del lib[g][rid]
            removed += 1

    added = {}
    files = sorted(glob.glob(os.path.join(DATA, "*.json")))
    for fp in files:
        name = os.path.basename(fp)
        try:
            doc = json.loads(open(fp, encoding="utf-8").read())
        except Exception as e:
            print(f"[!] {name} 解析失败: {e}")
            continue
        for e in doc.get("entries", []):
            g = e.get("game", "hades1")
            targets = ["hades1", "hades2"] if g == "both" else [g]
            for tgt in targets:
                lib.setdefault(tgt, {})
                lib[tgt][e["id"]] = {
                    "id": e["id"],
                    "title": e["title"],
                    "kind": e.get("kind", "社区常识"),
                    "aliases": e.get("aliases") or [],
                    "answer": e.get("answer") or "",
                    "source": e.get("source") or "",
                    "weapon": None,
                    "conditions": [],
                    "flat": True,
                    "depth": 0,
                }
                added[tgt] = added.get(tgt, 0) + 1

    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)

    print(f"[OK] 合并 {len(files)} 个数据文件")
    print(f"  清理旧条目 {removed} 条")
    for g in ("hades1", "hades2"):
        print(f"  {g}: +{added.get(g,0)} 条，共 {len(lib.get(g,{}))} 条")


if __name__ == "__main__":
    main()
