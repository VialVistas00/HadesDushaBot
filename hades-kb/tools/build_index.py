#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 raw/ 生成检索层：
  index/entries.jsonl   每个文本条目一条记录（Id / InheritFrom / 文案字段 / 所属文件 / 语言）
  index/symbols.jsonl   Lua 脚本里的顶层定义符号（表名 / 函数名）→ 文件 + 行号
  index/files.tsv       文件级目录表（游戏 / 类别 / 路径 / 大小 / 行数）

供知识库检索器（kb.py）与机器人 prompt 拼装使用。
"""
import json, re, sys
from pathlib import Path

KB = Path(r"D:\数据文件\项目\Hades杜莎bot\hades-kb")
RAW = KB / "raw"
IDX = KB / "index"
IDX.mkdir(parents=True, exist_ok=True)

KV_RE = re.compile(r'^([A-Za-z_][\w\.]*)\s*=\s*(.*)$')
ID_LINE_RE = re.compile(r'^Id\s*=')

TEXT_FIELDS = ("DisplayName", "Description", "Text", "Title", "Hint", "Subtitle",
               "Line", "Name", "Speech", "Intro", "Notes", "Desc", "ShortText",
               "LongText", "FlavorText", "DisplayDescription")


def strip_comments(src: str) -> str:
    return re.sub(r'/\*.*?\*/', '', src, flags=re.S)


def iter_lines(src: str):
    """按行迭代 (depth, 内容)，正确跳过字符串内的换行与花括号。"""
    n = len(src)
    i = 0
    depth = 0
    buf = []
    while i < n:
        ch = src[i]
        if ch == '"':
            j = i + 1
            while j < n:
                if src[j] == '\\':
                    j += 2
                    continue
                if src[j] == '"':
                    break
                j += 1
            buf.append(src[i:j + 1])
            i = j + 1
            continue
        if ch == '{':
            depth += 1
            buf.append(ch)
            i += 1
            continue
        if ch == '}':
            depth -= 1
            buf.append(ch)
            i += 1
            continue
        if ch in '\r\n':
            line = ''.join(buf).strip()
            buf = []
            if line:
                yield depth, line
            i += 1
            continue
        buf.append(ch)
        i += 1
    tail = ''.join(buf).strip()
    if tail:
        yield depth, tail


def unquote(v: str) -> str:
    v = v.strip().rstrip(',')
    if v.startswith('"') and v.endswith('"') and len(v) >= 2:
        v = v[1:-1]
    return v


def parse_sjson_entries(path: Path):
    """以 `Id = "..."` 作为条目锚点：收集它之后、下一个 Id 之前、且处于同一深度的键。"""
    try:
        src = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return []
    src = strip_comments(src)

    entries = []
    cur = None
    cur_depth = None
    for depth, line in iter_lines(src):
        if line in ('{', '}', '[', ']'):
            continue
        m = KV_RE.match(line)
        if not m:
            continue
        k, v = m.group(1), unquote(m.group(2))
        if k == 'Id':
            cur = {'Id': v}
            cur_depth = depth
            entries.append(cur)
            continue
        if cur is not None and depth == cur_depth:
            if k not in cur:
                cur[k] = v
    return entries


def text_entries_from_sjson(path: Path, game: str, rel: Path):
    out = []
    for e in parse_sjson_entries(path):
        fields = {f: e[f] for f in TEXT_FIELDS if f in e and e[f] not in ('true', 'false')}
        text = " | ".join(f"{k}: {v}" for k, v in fields.items())
        out.append({
            "game": game,
            "file": rel.as_posix(),
            "id": e["Id"],
            "inherit": e.get("InheritFrom", ""),
            "fields": fields,
            "text": text,
        })
    return out


LUA_TABLE_RE = re.compile(r'^\s*(?:GameData\.)?([A-Za-z_]\w*)\s*=\s*$', re.M)
LUA_TABLE_INLINE_RE = re.compile(r'^\s*(?:GameData\.)?([A-Za-z_]\w*)\s*=\s*\{', re.M)
LUA_FUNC_RE = re.compile(r'^\s*function\s+([A-Za-z_][\w\.:]*)\s*\(', re.M)
LUA_LOCAL_FUNC_RE = re.compile(r'^\s*local\s+function\s+([A-Za-z_][\w\.:]*)\s*\(', re.M)


def symbols_from_lua(path: Path, game: str, rel: Path):
    out = []
    try:
        src = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return out
    for rx, kind in ((LUA_TABLE_RE, "table"), (LUA_TABLE_INLINE_RE, "table"),
                     (LUA_FUNC_RE, "function"), (LUA_LOCAL_FUNC_RE, "function")):
        for m in rx.finditer(src):
            line = src.count("\n", 0, m.start()) + 1
            out.append({"game": game, "file": rel.as_posix(), "kind": kind,
                        "name": m.group(1), "line": line})
    seen = set()
    uniq = []
    for s in out:
        key = (s["name"], s["kind"], s["file"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(s)
    return uniq


def main():
    n_entries = n_symbols = 0
    files_rows = []
    with open(IDX / "entries.jsonl", "w", encoding="utf-8") as ef, \
         open(IDX / "symbols.jsonl", "w", encoding="utf-8") as sf:
        for game in ("hades1", "hades2"):
            base = RAW / game
            if not base.exists():
                continue
            for path in sorted(base.rglob("*")):
                if not path.is_file():
                    continue
                rel = path.relative_to(base)
                suffix = path.suffix.lower()
                try:
                    with open(path, "rb") as fh:
                        n_lines = sum(1 for _ in fh)
                except Exception:
                    n_lines = 0
                files_rows.append((game, rel.as_posix(), path.stat().st_size, n_lines))

                if suffix == ".sjson":
                    for e in text_entries_from_sjson(path, game, rel):
                        ef.write(json.dumps(e, ensure_ascii=False) + "\n")
                        n_entries += 1
                elif suffix == ".lua":
                    for s in symbols_from_lua(path, game, rel):
                        sf.write(json.dumps(s, ensure_ascii=False) + "\n")
                        n_symbols += 1

    with open(IDX / "files.tsv", "w", encoding="utf-8", newline="") as f:
        f.write("game\tpath\tbytes\tlines\n")
        for r in files_rows:
            f.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\n")

    print(f"[OK] entries.jsonl = {n_entries} 条文本条目")
    print(f"[OK] symbols.jsonl = {n_symbols} 条 Lua 符号")
    print(f"[OK] files.tsv     = {len(files_rows)} 个文件")


if __name__ == "__main__":
    main()
