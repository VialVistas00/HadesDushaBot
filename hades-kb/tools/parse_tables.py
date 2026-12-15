#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hades 源码表解析器：把 Lua 数据表 + SJSON 文本解析成结构化 JSON，
再基于 GameStateRequirements 等字段建立跨表关系图。

解决的问题：单点检索回答不了"X 怎么解锁"这类需要跨文件串条件的问题。
例如关羽形态：
  WeaponUpgradeData.lua:SpearWeapon[4].GameStateRequirements
    → RequiredTextLines: AchillesRevealsGuanYuAspect01
    → NPCData.lua:AchillesRevealsGuanYuAspect01 的 7 条前置条件
    → 每条条件又指向别的表（RequiredSeenRooms / RequiredCosmetics ...）

产出：
  index/tables.json     所有顶层数据表（名 → 条目列表）
  index/relations.json  引用边（from 表.条目 → to 表.条目 / 文本行 / 房间 / 道具）
"""
import json, re, sys
from pathlib import Path
from collections import defaultdict

import os
KB = Path(os.environ.get("HADES_KB_DIR", r"D:\数据文件\项目\Hades杜莎bot\hades-kb"))
RAW = Path(os.environ["HADES_RAW"]) if os.environ.get("HADES_RAW") else KB / "raw"
IDX = KB / "index"

# ---------------------------------------------------------------- Lua 词法
COMMENT_RE = re.compile(r'--\[\[.*?\]\]|--[^\n]*', re.S)
STRING_RE = re.compile(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\'')


def strip_comments(s: str) -> str:
    """去掉 Lua 注释，但保留字符串内的 -- 。"""
    out = []
    i, n = 0, len(s)
    while i < n:
        ch = s[i]
        if ch in '"\'':
            q = ch
            j = i + 1
            while j < n:
                if s[j] == '\\':
                    j += 2
                    continue
                if s[j] == q:
                    j += 1
                    break
                j += 1
            out.append(s[i:j])
            i = j
            continue
        if s[i:i + 2] == '--':
            # 注释到行尾（--[[ ]] 也按行尾处理，够用）
            j = s.find('\n', i)
            i = n if j < 0 else j
            continue
        out.append(ch)
        i += 1
    return ''.join(out)


class LuaParser:
    """极简 Lua 表字面量解析器：只处理 Key = value / [k] = v / 数组元素。"""

    def __init__(self, src):
        self.s = src
        self.i = 0
        self.n = len(src)

    def ws(self):
        while self.i < self.n and self.s[self.i] in ' \t\r\n':
            self.i += 1

    def parse_value(self):
        self.ws()
        if self.i >= self.n:
            return None
        ch = self.s[self.i]
        if ch == '{':
            return self.parse_table()
        if ch in '"\'':
            return self.parse_string()
        # number / ident / true / false / nil
        j = self.i
        while j < self.n and (self.s[j].isalnum() or self.s[j] in '._-+'):
            j += 1
        tok = self.s[self.i:j]
        self.i = j
        if tok == 'true':
            return True
        if tok == 'false':
            return False
        if tok == 'nil':
            return None
        try:
            if '.' in tok or 'e' in tok.lower():
                return float(tok)
            return int(tok)
        except ValueError:
            return tok

    def parse_string(self):
        q = self.s[self.i]
        j = self.i + 1
        buf = []
        while j < self.n:
            c = self.s[j]
            if c == '\\':
                nxt = self.s[j + 1:j + 2]
                buf.append({'n': '\n', 't': '\t', '"': '"', "'": "'", '\\': '\\'}.get(nxt, nxt))
                j += 2
                continue
            if c == q:
                break
            buf.append(c)
            j += 1
        self.i = j + 1
        return ''.join(buf)

    def parse_table(self):
        assert self.s[self.i] == '{'
        self.i += 1
        arr = []
        named = {}
        guard = 0
        while True:
            guard += 1
            if guard > 40_000_000:
                raise RuntimeError("parse_table guard tripped")
            self.ws()
            if self.i >= self.n:
                break
            if self.s[self.i] == '}':
                self.i += 1
                break
            if self.s[self.i] in ',;':
                self.i += 1
                continue
            start = self.i
            # 尝试识别 Key = value
            m = re.match(r'\[?\s*([A-Za-z_][\w]*)\s*\]?\s*=', self.s[self.i:])
            if m:
                self.i += m.end()
                named[m.group(1)] = self.parse_value()
            else:
                val = self.parse_value()
                arr.append(val)
            # 死循环保护：一旦没有任何前进，强制跳过一个字符
            if self.i == start:
                self.i += 1
            if self.s[self.i:self.i + 1] in (',', ';'):
                self.i += 1
        if arr and named:
            return {"__array": arr, **named}
        if named:
            return named
        return arr


def load_lua_tables(path: Path):
    """返回 {表名: 值}；只取顶层 `Name = { ... }` 与 `GameData.Name = {...}`。"""
    out = {}
    try:
        src = path.read_text(encoding="utf-8-sig", errors="replace")
    except Exception:
        return out
    src = strip_comments(src)
    # 顶层赋值：行首（可有 GameData. 前缀）
    pat = re.compile(r'(?m)^(?:GameData\.)?([A-Za-z_]\w*)\s*=\s*\{')
    for m in pat.finditer(src):
        name = m.group(1)
        p = LuaParser(src)
        p.i = m.end() - 1  # 指向 '{'
        try:
            val = p.parse_table()
        except Exception:
            continue
        out[name] = val
    return out


def script_dir(base: Path, game: str):
    """兼容两种布局：raw/hadesX/Scripts 或 raw/hadesX（直接是脚本）。"""
    for cand in (base / game / "Scripts", base / game):
        if cand.exists() and any(cand.glob("*.lua")):
            return cand
    return None


def main():
    result = {}
    for game in ("hades1", "hades2"):
        base = script_dir(RAW, game)
        if base is None:
            print(f"  [skip] {game}: 找不到脚本目录（RAW={RAW}）")
            continue
        tables = {}
        for f in sorted(base.glob("*.lua")):
            t = load_lua_tables(f)
            for k, v in t.items():
                if k in tables:
                    if isinstance(tables[k], dict) and isinstance(v, dict):
                        tables[k].update(v)
                else:
                    tables[k] = v
        result[game] = {"src": str(base.name), "file_count": len(list(base.glob('*.lua'))),
                        "table_count": len(tables), "tables": tables}
        print(f"  {game}: {len(tables)} 个顶层表（{base.name}）")

    IDX.mkdir(parents=True, exist_ok=True)
    out = IDX / "tables.json"
    out.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] {out}  {out.stat().st_size/1048576:.1f} MB")


if __name__ == "__main__":
    main()
