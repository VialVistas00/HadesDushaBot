# -*- coding: utf-8 -*-
"""每小时巡检：找出「答不上来 / 答案不准确」的问题，输出可执行的修复清单。

判定来源（由强到弱）：
  A. 机器人回答里含推脱词（原文没写 / 查不到 / 给不出 / 资料库缺失 …）
  B. 工具调用里 hades_recipe 返回了「没有找到」，随后仍在作答（说明靠猜）
  C. 用户追问/质疑词（不对 / 错了 / 还是有 / 没有啊 / 你是不是搞错）
  D. 知识库里 kind=数值数据 但 answer 里没有具体数字的条目

产物：
  _work/gaps_report.md   人类可读清单
  _work/gaps_todo.json   机器可读待办

用法（在 VM 上跑）：
  python scan_gaps.py
"""
import json
import os
import re
import sys
import glob
from datetime import datetime, timedelta

KB = os.environ.get("HADES_KB_DIR", r"D:\hades-kb")
BRIDGE = r"C:\qq-bridge"
OUT_DIR = os.path.join(KB, "_work")
os.makedirs(OUT_DIR, exist_ok=True)

# ── 判定词表 ────────────────────────────────────────────────────────────
GIVEUP = [
    "原文里没写", "原文没写", "资料库里没", "资料库缺", "查不到", "没查到",
    "没有收录", "给不出", "取不到", "无法确认", "不确定", "不清楚",
    "没有具体数字", "没有统一数字", "没有找到", "资料库没有",
]
CHALLENGE = [
    "还是没有", "还是有", "没有啊", "不对", "错了", "弄混", "搞错",
    "你是不是", "又翻", "翻了", "还是没", "没找到具体", "给不出准确",
]

# ── 读取问答日志 ────────────────────────────────────────────────────────
def read_lines(path, limit=None, encoding="utf-8"):
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding=encoding, errors="ignore") as f:
            lines = f.read().split("\n")
        return lines[-limit:] if limit else lines
    except Exception:
        return []


def scan_bridge_log():
    """从 bridge.out 里找 AI 内部输出（含推脱词的回答）。"""
    hits = []
    for path in (os.path.join(BRIDGE, "logs", "bridge.out"),
                 os.path.join(BRIDGE, "logs", "bridge.out.1")):
        lines = read_lines(path, limit=8000)
        for i, l in enumerate(lines):
            if "AI 内部输出" in l or "AI 输出" in l:
                seg = "\n".join(lines[i:i + 6])
                if any(w in seg for w in GIVEUP):
                    hits.append({
                        "src": os.path.basename(path),
                        "line": seg[:900],
                    })
    return hits


def scan_activity():
    """从 qq-activity.log 里找用户质疑。"""
    hits = []
    path = os.path.join(BRIDGE, "state", "qq-activity.log")
    lines = read_lines(path, limit=4000)
    for l in lines:
        if "消息已入未读" in l and any(w in l for w in CHALLENGE):
            hits.append(l.strip()[:300])
    return hits


def scan_tool_calls():
    """hades_recipe 返回『没有找到』却仍在作答的调用。"""
    hits = []
    path = os.path.join(BRIDGE, "state", "tool-calls.jsonl")
    if not os.path.isfile(path):
        return hits
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for l in f:
                try:
                    j = json.loads(l)
                except Exception:
                    continue
                if j.get("type") != "result":
                    continue
                out = str(j.get("result") or "")
                if "没有找到" in out and "hades_recipe" in str(j.get("tool", "")):
                    hits.append({
                        "tool": j.get("tool"),
                        "args": str(j.get("args"))[:160],
                        "time": j.get("time"),
                    })
    except Exception:
        pass
    return hits


def scan_library_gaps():
    """数值数据类条目里 answer 不含数字的。"""
    lib_path = os.path.join(KB, "index", "recipe_lib.json")
    gaps = []
    try:
        lib = json.loads(open(lib_path, encoding="utf-8").read())
    except Exception:
        return gaps
    for g in lib:
        for rid, r in lib[g].items():
            if r.get("kind") != "数值数据":
                continue
            ans = r.get("answer") or ""
            if not ans:
                gaps.append({"game": g, "id": rid, "title": r.get("title"), "why": "无答案"})
                continue
            # 有数字（百分比或纯数字）
            if not re.search(r"\d", ans):
                gaps.append({"game": g, "id": rid, "title": r.get("title"), "why": "无任何数字"})
    return gaps


def main():
    stamp = datetime.now().isoformat(timespec="seconds")
    giveup = scan_bridge_log()
    challenge = scan_activity()
    recipe_miss = scan_tool_calls()
    lib_gaps = scan_library_gaps()

    todo = []
    for h in giveup:
        todo.append({"type": "answer_giveup", "detail": h})
    for c in challenge:
        todo.append({"type": "user_challenge", "detail": c})
    for r in recipe_miss:
        todo.append({"type": "recipe_miss", "detail": r})
    for gap in lib_gaps:
        todo.append({"type": "library_gap", "detail": gap})

    report = []
    report.append("# Hades 知识库缺口巡检 · %s\n" % stamp)
    report.append("## 汇总\n")
    report.append("| 类型 | 数量 |")
    report.append("|---|---|")
    report.append("| 回答推脱（原文没写/查不到） | %d |" % len(giveup))
    report.append("| 用户质疑（不对/还是有） | %d |" % len(challenge))
    report.append("| 配方未命中仍作答 | %d |" % len(recipe_miss))
    report.append("| 库内数值条目无数字 | %d |" % len(lib_gaps))
    report.append("")

    if giveup:
        report.append("## 一、回答推脱（重点）\n")
        for h in giveup[:15]:
            report.append("```")
            report.append(h["line"])
            report.append("```\n")

    if challenge:
        report.append("## 二、用户质疑\n")
        for c in challenge[:20]:
            report.append("- %s" % c)
        report.append("")

    if recipe_miss:
        report.append("## 三、配方未命中\n")
        for r in recipe_miss[:15]:
            report.append("- [%s] %s → %s" % (r.get("time", ""), r.get("tool"), r.get("args")))
        report.append("")

    if lib_gaps:
        report.append("## 四、库内数值条目缺数字\n")
        for g in lib_gaps[:30]:
            report.append("- %s / %s 「%s」：%s" % (g["game"], g["id"], g["title"], g["why"]))
        report.append("")

    if not todo:
        report.append("## 结果\n\n本轮没有发现缺口。\n")

    rp = os.path.join(OUT_DIR, "gaps_report.md")
    open(rp, "w", encoding="utf-8").write("\n".join(report))

    tp = os.path.join(OUT_DIR, "gaps_todo.json")
    open(tp, "w", encoding="utf-8").write(json.dumps(
        {"time": stamp, "count": len(todo), "items": todo}, ensure_ascii=False, indent=2))

    print("[OK] %s" % rp)
    print("[OK] %s" % tp)
    print("缺口合计 %d 条（推脱%d / 质疑%d / 未命中%d / 库缺%d）" % (
        len(todo), len(giveup), len(challenge), len(recipe_miss), len(lib_gaps)))


if __name__ == "__main__":
    main()
