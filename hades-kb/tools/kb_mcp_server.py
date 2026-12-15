#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hades 知识库 MCP 服务器（stdio JSON-RPC 2.0，零依赖）。

给机器人 / DSH agent 暴露 5 个工具：
  hades_search   中/英文提问 → 权威文本证据 + 代码符号引用
  hades_entry    精确 Id → 该条目的全部语言文案
  hades_code     标识符 → 文件:行 上下文
  hades_file     读知识库里的原文文件
  hades_stats    库规模概览

运行：python hades-kb/tools/kb_mcp_server.py
"""
import json, sys, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from kb import KB  # noqa: E402

KB_INST = KB()


def tool_search(args):
    q = args.get("query") or args.get("q") or ""
    game = args.get("game")
    limit = int(args.get("limit") or 8)
    if game in ("", "auto", "both"):
        game = None
    pack = KB_INST.answer(q, game=game, limit=limit)
    lines = [f"# 检索：{q}",
             f"命中术语：{', '.join(pack['matched_glossary']) or '（无）'}",
             f"扩展词：{', '.join(pack['expanded_terms']) or '（无）'}", ""]
    texts = [s for s in pack["sources"] if s["kind"] == "text"]
    syms = [s for s in pack["sources"] if s["kind"] == "symbol"]
    if texts:
        lines.append("## 游戏文本证据（权威）")
        for i, s in enumerate(texts, 1):
            lines.append(f"[{i}] {s['cite']}")
            if s.get("snippet"):
                lines.append(f"    {s['snippet']}")
        lines.append("")
    if syms:
        lines.append("## 代码/数据位置")
        for s in syms:
            lines.append(f"- {s['cite']}")
    if not texts and not syms:
        lines.append("（无命中。可换关键词，或先用 hades_stats 确认库已就绪。）")
    return "\n".join(lines)


def tool_entry(args):
    eid = args.get("id") or ""
    game = args.get("game") or None
    rows = KB_INST.get_entry(eid, game=game)
    if not rows:
        return f"未找到 Id：{eid}"
    out = [f"# Id = {eid}（{len(rows)} 条语言记录）"]
    for r in rows:
        out.append(f"\n## [{r['game']}] {r['lang']}  ← {r['file']}"
                   + (f"  (继承 {r['inherit']})" if r["inherit"] else ""))
        out.append(r["text"])
    return "\n".join(out)


def tool_code(args):
    ident = args.get("identifier") or ""
    lines = int(args.get("lines") or 40)
    game = args.get("game") or None
    r = KB_INST.context(ident, lines=lines, game=game)
    if not r:
        hits = KB_INST.grep(ident, game=game, limit=10)
        if not hits:
            return f"未找到标识符：{ident}"
        return "\n".join(f"{h['game']}/{h['file']}:{h['line']}\t{h['text']}" for h in hits)
    head = f"# {r['path']}  行 {r['start']}-{r['end']}（命中行 {r['matched_line']}）"
    return head + "\n" + r["content"]


def tool_file(args):
    rel = args.get("path") or ""
    start = int(args.get("start") or 1)
    lines = int(args.get("lines") or 150)
    game = args.get("game") or None
    r = KB_INST.read_file(rel, game=game, start=start, lines=lines)
    if not r:
        return f"未找到文件：{rel}（路径相对 raw/hades1 或 raw/hades2）"
    return f"# {r['path']}  行 {r['start']}-{r['end']}\n" + r["content"]


def tool_stats(_args):
    return json.dumps(KB_INST.stats(), ensure_ascii=False, indent=1)


TOOLS = {
    "hades_search": {
        "fn": tool_search,
        "schema": {
            "name": "hades_search",
            "description": "在 Hades / Hades II 的游戏源码与文本知识库中检索。答案必须基于返回的证据引用，"
                           "引用格式为 [hades1|hades2] 文件路径 :: 条目Id。支持中文提问（自动映射游戏术语）。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "问题或关键词，中英文均可"},
                    "game": {"type": "string", "enum": ["hades1", "hades2", "both"],
                             "description": "限定游戏；both 表示两作都查"},
                    "limit": {"type": "integer", "description": "返回条数，默认 8"},
                },
                "required": ["query"],
            },
        },
    },
    "hades_entry": {
        "fn": tool_entry,
        "schema": {
            "name": "hades_entry",
            "description": "按游戏内文本条目 Id 精确取回全部语言文案（含 zh-CN/en 等多语言）。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "description": "文本条目 Id，如 ZeusWeaponTrait"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"]},
                },
                "required": ["id"],
            },
        },
    },
    "hades_code": {
        "fn": tool_code,
        "schema": {
            "name": "hades_code",
            "description": "按标识符（表名/函数名/字段名）定位到 Lua 源码或数据表，返回文件:行 与上下文。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "identifier": {"type": "string", "description": "如 ZeusUpgrade、CalcDamage"},
                    "lines": {"type": "integer", "description": "上下文行数，默认 40"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"]},
                },
                "required": ["identifier"],
            },
        },
    },
    "hades_file": {
        "fn": tool_file,
        "schema": {
            "name": "hades_file",
            "description": "读取知识库中的原文文件（路径相对 raw/hades1 或 raw/hades2，如 Scripts/TraitData.lua）。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "start": {"type": "integer"},
                    "lines": {"type": "integer"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"]},
                },
                "required": ["path"],
            },
        },
    },
    "hades_stats": {
        "fn": tool_stats,
        "schema": {
            "name": "hades_stats",
            "description": "知识库规模：两作的文本条目数、Lua 符号数、文件数、语言列表。",
            "inputSchema": {"type": "object", "properties": {}},
        },
    },
}


def send(msg):
    data = json.dumps(msg, ensure_ascii=False)
    sys.stdout.write(data + "\n")
    sys.stdout.flush()


def handle(req):
    method = req.get("method")
    rid = req.get("id")
    params = req.get("params") or {}
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "hades-kb", "version": "1.0.0"},
        }}
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid,
                "result": {"tools": [t["schema"] for t in TOOLS.values()]}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        t = TOOLS.get(name)
        if not t:
            return {"jsonrpc": "2.0", "id": rid,
                    "error": {"code": -32602, "message": f"unknown tool {name}"}}
        try:
            text = t["fn"](args)
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text", "text": f"工具执行失败：{e}"}],
                "isError": True}}
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "content": [{"type": "text", "text": text}]}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    return {"jsonrpc": "2.0", "id": rid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}


def main():
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except Exception:
            continue
        resp = handle(req)
        if resp is not None:
            send(resp)


if __name__ == "__main__":
    main()
