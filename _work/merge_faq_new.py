# -*- coding: utf-8 -*-
"""把 data/ 下所有 *.json 知识文件合并进 recipe_lib.json。

支持的文件格式：
  { "entries": [ {id, title, kind, game, aliases, answer, description,
                  flat, steps, sources, source, tier}, ... ] }

新增条目会放进各自声明的 kind（缺省 "社区常识"）。
每次运行会先清掉旧的同类条目，避免重复堆积。

2026-11-27 增强（本轮巡检）：
  - 透传 description / steps / flat / sources / tier
  - flat 归一为 list（库内旧条目有 flat=True 的布尔标记，会让
    scan_gaps.py 的 " ".join(flat) 抛 TypeError）
  - 只有 aliases/answer 的老格式仍然照旧可用
"""
import json
import os
import glob

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(KB, "data")
LIB = os.path.join(KB, "index", "recipe_lib.json")

# 这些 kind 完全由 data/*.json 提供，合并前先清空
MANAGED_KINDS = {"社区常识", "好感事件", "路线解锁", "系统机制", "武器形态", "数值数据"}


def _as_list(v):
    if isinstance(v, (list, tuple)):
        return list(v)
    if isinstance(v, str) and v.strip():
        return [v]
    return []


def main():
    lib = json.loads(open(LIB, encoding="utf-8").read())

    # 清掉上一次合并的条目（只清人工管理的 kind）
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
            if not isinstance(e, dict) or not e.get("id"):
                print(f"[!] {name} 有缺 id 的条目，跳过")
                continue
            g = e.get("game", "hades1")
            targets = ["hades1", "hades2"] if g == "both" else [g]
            flat = _as_list(e.get("flat"))
            steps = _as_list(e.get("steps"))
            sources = _as_list(e.get("sources"))
            if not sources:
                sources = _as_list(e.get("source"))
            for tgt in targets:
                lib.setdefault(tgt, {})
                lib[tgt][e["id"]] = {
                    "id": e["id"],
                    "title": e.get("title") or e["id"],
                    "kind": e.get("kind", "社区常识"),
                    "game": tgt,
                    "tier": e.get("tier") or "",
                    "weapon": e.get("weapon"),
                    "conditions": [],
                    "aliases": _as_list(e.get("aliases")),
                    "answer": e.get("answer") or "",
                    "description": e.get("description") or "",
                    "steps": steps,
                    "flat": flat,
                    "sources": sources,
                    "source": e.get("source") or "",
                    "depth": 0,
                }
                added[tgt] = added.get(tgt, 0) + 1

    tmp = LIB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)
    os.replace(tmp, LIB)

    print(f"[OK] 合并 {len(files)} 个数据文件")
    print(f"  清理旧条目 {removed} 条")
    for g in ("hades1", "hades2"):
        print(f"  {g}: +{added.get(g,0)} 条，共 {len(lib.get(g,{}))} 条")


if __name__ == "__main__":
    main()
