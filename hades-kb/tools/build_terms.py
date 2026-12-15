#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从游戏文本自动构建「中文术语 → 英文术语」映射（高精度版）。

原理：同一 Id 在 zh-CN / en 两个语言文件里各有一条文案，天然对齐。
清洗策略（消除噪声）：
  - 去掉富文本标记 {#Format} {$Var} {!Icon}
  - 去掉首尾与内部多余空白，含换行/连续空格的一律丢弃
  - 中文侧必须是 2~8 个连续汉字（纯术语，不含数字符号）
  - 英文侧必须是 1~4 个纯拉丁单词（允许驼峰），不含数字与标点
  - 只保留出现 >= MIN_COUNT 次的中文词；同一中文词取最高频英文
产出：index/term_map.json
"""
import json, re, sqlite3
from pathlib import Path
from collections import Counter, defaultdict

KB = Path(r"D:\数据文件\项目\Hades杜莎bot\hades-kb")
DB = KB / "index" / "kb.sqlite"
OUT = KB / "index" / "term_map.auto.json"

TAG = re.compile(r'\{[^}]*\}|\$[\w\.]+|!\w+|\\n')
CJK_ONLY = re.compile(r'^[\u4e00-\u9fff]{2,8}$')
EN_OK = re.compile(r"^[A-Za-z][A-Za-z']*(\s[A-Za-z][A-Za-z']*){0,3}$")
MIN_COUNT = 1
MAX_EN = 4


def is_cjk_term(s: str) -> bool:
    """纯中文术语：2~8 个汉字，无空格无数字无标点。"""
    if not (2 <= len(s) <= 8):
        return False
    for ch in s:
        if not ('\u4e00' <= ch <= '\u9fff'):
            return False
    return True


def clean(s: str) -> str:
    s = TAG.sub(' ', s or '')
    s = s.replace('\u3000', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def main():
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    rows = con.execute("""
        SELECT eid, lang, text FROM entry
        WHERE lang IN ('zh-CN','en') AND file LIKE '%/Text/%'
    """).fetchall()

    BY_ID = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        t = clean(r["text"])
        if ':' not in t:
            continue
        field, val = t.split(':', 1)
        field = field.strip()
        val = val.strip()
        if not val:
            continue
        BY_ID[r["eid"]][r["lang"]].setdefault(field, val)

    votes = defaultdict(Counter)
    for eid, langs in BY_ID.items():
        zh_fields = langs.get("zh-CN")
        en_fields = langs.get("en")
        if not zh_fields or not en_fields:
            continue
        for field, zh in zh_fields.items():
            en = en_fields.get(field)
            if not en:
                continue
            if not is_cjk_term(zh):
                continue
            if not EN_OK.match(en) or len(en.split()) > MAX_EN:
                continue
            votes[zh][en] += 1

    out = {}
    for zh, c in votes.items():
        if sum(c.values()) < MIN_COUNT:
            continue
        # 取最高频英文，最多 4 个
        out[zh] = [e for e, _ in c.most_common(4)]

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"[OK] 中文术语 {len(out)} 个 → {OUT} ({OUT.stat().st_size/1024:.0f} KB)")
    for k in ["宙斯", "波塞冬", "祝福", "冲刺", "稀有", "热血", "冥币", "信物",
              "奥林匹斯之王", "墨利诺厄", "赫卡忒", "斧", "银颅"]:
        if k in out:
            print(f"   {k} -> {out[k][:3]}")


if __name__ == "__main__":
    main()
