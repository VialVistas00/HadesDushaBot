#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建检索用的 SQLite 库（第二版）。

设计要点：
1. 双列分词 —— SQLite FTS5 的 unicode61 会把整段中文当一个 token，中文检索命中率极低。
   因此额外生成一列 `tokens`：把中文拆成 2-gram（+ 单字），拉丁文按词切并小写。
   这样中文提问也能稳定命中，且可用 FTS5 列权重（eid 权重最高）。
2. 条目表 entry：元数据 + 原文（原文用于展示，不直接进 FTS）。
3. symbol 表：Lua 的 table / function 符号定位。
4. file 表：文件级目录（供 file 级检索与统计）。

产出：index/kb.sqlite
"""
import json, re, sqlite3, sys
from pathlib import Path

KB = Path(r"D:\数据文件\项目\Hades杜莎bot\hades-kb")
IDX = KB / "index"
RAW = KB / "raw"

CJK = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]')
LAT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*|\d+')


def tokenize(s: str) -> str:
    """生成给 FTS5 用的 token 串。"""
    if not s:
        return ""
    out = []
    # 拉丁词元（小写，并保留原大小写原样一份，便于标识符精确匹配）
    for m in LAT.finditer(s):
        w = m.group(0)
        out.append(w.lower())
    # 中文：按连续中文段做 2-gram + 单字
    for run in re.findall(r'[\u3400-\u4dbf\u4e00-\u9fff]+', s):
        n = len(run)
        if n == 1:
            out.append(run)
        else:
            for i in range(n - 1):
                out.append(run[i:i + 2])
            # 单字也留（提高短查询召回）
            for ch in run:
                out.append(ch)
    # 日文假名 / 韩文段：整段 + 2-gram
    for run in re.findall(r'[\u3040-\u30ff\uac00-\ud7af]+', s):
        out.append(run)
        if len(run) > 2:
            for i in range(len(run) - 1):
                out.append(run[i:i + 2])
    return " ".join(out)


def lang_of(rel: str) -> str:
    langs = {"de", "en", "es", "fr", "it", "ja", "ko", "pl", "pt-BR", "ru",
             "zh-CN", "zh-TW", "tr", "uk", "el", "substitutions"}
    for p in rel.replace("\\", "/").split("/"):
        if p in langs:
            return p
    return "none"


def main():
    db = IDX / "kb.sqlite"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.execute("PRAGMA journal_mode=OFF")
    con.execute("PRAGMA synchronous=OFF")

    con.execute("""CREATE TABLE entry (
        id INTEGER PRIMARY KEY, game TEXT, lang TEXT, file TEXT,
        eid TEXT, inherit TEXT, text TEXT)""")
    con.execute("""CREATE VIRTUAL TABLE entry_fts USING fts5(
        eid, inherit, text, tokens,
        tokenize='unicode61 remove_diacritics 0')""")
    con.execute("""CREATE TABLE symbol (
        id INTEGER PRIMARY KEY, game TEXT, file TEXT, kind TEXT, name TEXT,
        line INT, lname TEXT)""")
    con.execute("CREATE INDEX idx_symbol_lname ON symbol(lname)")
    con.execute("CREATE INDEX idx_entry_eid ON entry(eid)")
    con.execute("CREATE INDEX idx_entry_gl ON entry(game, lang)")
    con.execute("CREATE TABLE file (id INTEGER PRIMARY KEY, game TEXT, path TEXT,"
                " bytes INT, lines INT, cat TEXT)")
    con.execute("CREATE INDEX idx_file_path ON file(game, path)")

    n = 0
    batch = []
    with open(IDX / "entries.jsonl", encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            n += 1
            lang = lang_of(e["file"])
            text = e["text"]
            row = (n, e["game"], lang, e["file"], e["id"], e.get("inherit", ""), text)
            batch.append((row, (
                str(n),
                tokenize(e["id"]),
                tokenize(e.get("inherit", "")),
                tokenize(text),
                tokenize(e["id"] + " " + e.get("inherit", "") + " " + text),
            )))
            if len(batch) >= 40000:
                con.executemany("INSERT INTO entry VALUES (?,?,?,?,?,?,?)", [b[0] for b in batch])
                con.executemany("INSERT INTO entry_fts(rowid,eid,inherit,text,tokens) VALUES (?,?,?,?,?)",
                                [b[1] for b in batch])
                batch = []
    if batch:
        con.executemany("INSERT INTO entry VALUES (?,?,?,?,?,?,?)", [b[0] for b in batch])
        con.executemany("INSERT INTO entry_fts(rowid,eid,inherit,text,tokens) VALUES (?,?,?,?,?)",
                        [b[1] for b in batch])
    print(f"[OK] entry + fts: {n} 行")

    syms = []
    with open(IDX / "symbols.jsonl", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            s = json.loads(line)
            syms.append((i, s["game"], s["file"], s["kind"], s["name"],
                         s["line"], s["name"].lower()))
    con.executemany("INSERT INTO symbol VALUES (?,?,?,?,?,?,?)", syms)
    print(f"[OK] symbol: {len(syms)} 行")

    rows = []
    with open(IDX / "files.tsv", encoding="utf-8") as f:
        next(f)
        for i, line in enumerate(f, 1):
            g, p, b, ln = line.rstrip("\n").split("\t")
            rows.append((i, g, p, int(b), int(ln), ""))
    con.executemany("INSERT INTO file VALUES (?,?,?,?,?,?)", rows)
    print(f"[OK] file: {len(rows)} 行")

    con.commit()
    con.execute("INSERT INTO entry_fts(entry_fts) VALUES('optimize')")
    con.commit()
    con.close()
    print(f"[OK] {db}  {db.stat().st_size/1048576:.1f} MB")


if __name__ == "__main__":
    main()
