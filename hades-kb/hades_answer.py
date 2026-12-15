#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
机器人接入层：把「@机器人 + 提问」变成「知识库检索 + 权威回答」。

两种用法：
  1) 作为库：from hades_answer import answer
     ans = answer("宙斯祝福怎么触发？", game="hades1")
     print(ans["reply"])        # 给人看的回答正文
     print(ans["citations"])    # 引用清单（可附在末尾）

  2) 作为命令行（给 QQ 桥接 / DSH 直接调）：
     python hades_answer.py "宙斯祝福怎么触发？" [--game hades1] [--json]

回答生成策略：
  · 检索包（文本证据 + 代码位置）→ 组织成「结论 / 依据 / 引用」
  · 只使用知识库里真实存在的条目，不编造；检索不到就明确说没找到
  · 不包含任何美术/音频信息（本库按设计不收录）
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kb import KB  # noqa: E402

TAG_RE = re.compile(r'\{[^}]*\}|\$[\w\.]+(?:\[\d+\])?')
CJK = re.compile(r'[\u4e00-\u9fff]')


def plain(s: str) -> str:
    """去掉游戏富文本标记，便于 QQ 等纯文本渠道显示。"""
    s = TAG_RE.sub('', s or '')
    s = s.replace('\\n', ' ').replace('\n', ' ')
    s = re.sub(r'\s{2,}', ' ', s)
    return s.strip()


def _fmt_source(s, idx):
    snip = plain(s.get("snippet", ""))
    snip = snip[:260]
    return f"{idx}. 【{s['game']}】{s['file']}\n   Id: {s['id']}  ({s['lang']})\n   {snip}"


def answer(question: str, game: str | None = None, limit: int = 6,
           with_code: bool = True) -> dict:
    kb = KB()
    pack = kb.answer(question, game=game, limit=limit, with_code=with_code)
    texts = [s for s in pack["sources"] if s["kind"] == "text" and plain(s.get("snippet", ""))]
    syms = [s for s in pack["sources"] if s["kind"] == "symbol"]

    if not texts and not syms:
        return {
            "question": question,
            "reply": "知识库里没检索到相关内容。可能这个词不是游戏里的正式称呼，"
                     "试试用游戏内写法（比如祝福名、角色名、物品名）。",
            "citations": [],
            "raw": pack,
        }

    lines = [f"【Hades 资料库】{question}"]
    lines.append("")
    lines.append("依据（游戏内官方文本）：")
    for i, s in enumerate(texts[:limit], 1):
        lines.append(_fmt_source(s, i))

    if syms:
        lines.append("")
        lines.append("代码/数据位置：")
        for s in syms[:6]:
            lines.append(f"· {s['cite']}")

    citations = [f"{s['game']} :: {s['file']} :: {s['id']}" for s in texts]
    citations += [f"{s['game']} :: {s['file']}:{s['line']}" for s in syms]

    return {
        "question": question,
        "reply": "\n".join(lines),
        "citations": citations,
        "matched_glossary": pack.get("matched_glossary", []),
        "expanded_terms": pack.get("expanded_terms", []),
        "raw": pack,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--game", default=None, choices=[None, "hades1", "hades2", "both"])
    ap.add_argument("--limit", type=int, default=6)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    g = None if a.game in (None, "both") else a.game
    out = answer(a.question, game=g, limit=a.limit)
    if a.json:
        print(json.dumps({k: v for k, v in out.items() if k != "raw"},
                         ensure_ascii=False, indent=1))
    else:
        print(out["reply"])


if __name__ == "__main__":
    main()
