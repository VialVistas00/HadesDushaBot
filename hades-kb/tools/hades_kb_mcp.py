#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hades 知识库 MCP 服务器（stdio，给 DSH 装载用）

DSH 通过 @deepseek-ai/dsh-mcp-client 以 stdio 方式装载本文件，
工具会在模型侧暴露为 mcp__hades-kb__*。

设计要点：
1. 每次工具调用先 ping 一次 HTTP 服务（127.0.0.1:8137），拿不到就明确报错，
   不让模型自己编答案。
2. 工具返回的是"可直接引用的证据"，含 game / 文件 / Id / 原文。
3. 代际判定在 hades_search 内部完成：中文提问自动映射到 hades1 / hades2。
"""
import json, os, sys, urllib.request, urllib.parse, urllib.error

API = os.environ.get("HADES_KB_API", "http://127.0.0.1:8137")
TOKEN = os.environ.get("HADES_KB_TOKEN", "")
if not TOKEN:
    try:
        with open("/etc/hades-kb/token", "r", encoding="utf-8") as f:
            TOKEN = f.read().strip()
    except Exception:
        TOKEN = ""

TIMEOUT = float(os.environ.get("HADES_KB_TIMEOUT", "30"))


# ---------------------------------------------------------------- HTTP 调用
def api_get(path, params=None, timeout=None):
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url)
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=timeout or TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"知识库返回 HTTP {e.code}：{e.read().decode('utf-8', 'ignore')[:200]}")
    except urllib.error.URLError as e:
        raise RuntimeError(
            f"知识库服务不可达（{API}）：{e.reason}。"
            f"此时不要编造答案，如实告诉用户资料库暂时连不上。")
    except Exception as e:
        raise RuntimeError(f"知识库调用失败：{e}")


# ---------------------------------------------------------------- 工具实现
def tool_search(args):
    q = (args.get("query") or args.get("q") or "").strip()
    if not q:
        return "错误：query 不能为空。"
    params = {"q": q, "limit": int(args.get("limit") or 6)}
    game = args.get("game")
    if game in ("hades1", "hades2"):
        params["game"] = game

    d = api_get("/search", params)
    if not d.get("ok"):
        return f"检索失败：{d.get('error')}"

    if not d.get("hit"):
        return (f"【Hades 资料库】没有检索到与「{q}」相关的内容。\n"
                f"可能这不是游戏里的正式称呼。可以换个说法再查，或者如实告诉用户查不到。")

    lines = [f"【Hades 资料库检索结果】查询：{q}"]
    if d.get("matched_glossary"):
        lines.append(f"命中的游戏术语：{', '.join(d['matched_glossary'])}")
    if d.get("expanded_terms"):
        lines.append(f"对应英文：{', '.join(d['expanded_terms'][:8])}")
    lines.append("")

    if d.get("text"):
        lines.append("== 游戏内官方文本（这是回答的主要依据）==")
        for i, t in enumerate(d["text"], 1):
            lines.append(f"[{i}] {t['game'].upper()} · {t['file']}")
            lines.append(f"    条目Id: {t['id']}  语言: {t['lang']}")
            lines.append(f"    原文: {t['text'][:500]}")
        lines.append("")
    if d.get("code"):
        lines.append("== 代码 / 数据位置（要讲机制时引用）==")
        for c in d["code"][:6]:
            lines.append(f"· {c['game'].upper()} {c['file']}:{c['line']}")
    lines.append("")
    lines.append("引用格式：写出游戏名 + 条目Id 或 文件:行号，方便群友核对。")
    return "\n".join(lines)


def tool_answer(args):
    """直接给一段整理好的回答正文。"""
    q = (args.get("query") or "").strip()
    if not q:
        return "错误：query 不能为空。"
    params = {"q": q, "limit": int(args.get("limit") or 4)}
    game = args.get("game")
    if game in ("hades1", "hades2"):
        params["game"] = game
    d = api_get("/answer", params)
    if not d.get("ok"):
        return f"检索失败：{d.get('error')}"
    if not d.get("hit"):
        return f"【Hades 资料库】没有找到「{q}」的相关内容。"
    return d["reply"]


def tool_entry(args):
    eid = (args.get("id") or "").strip()
    if not eid:
        return "错误：id 不能为空。"
    params = {"id": eid}
    if args.get("game") in ("hades1", "hades2"):
        params["game"] = args["game"]
    d = api_get("/entry", params)
    if not d.get("ok"):
        return f"查询失败：{d.get('error')}"
    if not d.get("rows"):
        return f"没找到条目 Id「{eid}」。"
    out = [f"== 条目 {eid}（共 {d['count']} 条语言记录）=="]
    for r in d["rows"]:
        out.append(f"\n{r['lang']}: {r['text']}")
    return "\n".join(out)


def tool_code(args):
    ident = (args.get("identifier") or "").strip()
    if not ident:
        return "错误：identifier 不能为空。"
    params = {"ident": ident, "lines": int(args.get("lines") or 40)}
    if args.get("game") in ("hades1", "hades2"):
        params["game"] = args["game"]
    d = api_get("/code", params)
    if not d.get("ok"):
        return f"查询失败：{d.get('error')}"
    if not d.get("found"):
        hits = d.get("hits") or []
        if not hits:
            return f"没找到标识符「{ident}」。"
        return "\n".join(f"{h['game']} {h['file']}:{h['line']}\t{h['text'][:150]}" for h in hits[:10])
    return (f"== {d['path']}  行 {d['start']}-{d['end']}（命中 {d.get('matched_line')}）==\n"
            + d["content"])


def tool_recipe(args):
    """解锁配方：查静态预生成的 recipe_lib.json（不做重计算）。"""
    q = (args.get("query") or args.get("q") or "").strip()
    if not q:
        return "错误：query 不能为空。"
    game = args.get("game")
    if game not in ("hades1", "hades2"):
        game = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from recipe_lookup import lookup, format_recipe, kind_summary, all_recipes
    except Exception as e:
        return f"配方模块不可用：{e}"

    r = lookup(q, game=game)
    if r:
        return format_recipe(r)

    # 没找到：给出类别统计 + 提示
    try:
        stats = kind_summary(game)
    except Exception:
        stats = {}
    lines = [f"没有找到「{q}」对应的解锁配方。", ""]
    if stats:
        lines.append("当前配方库按类别收录：")
        for k, v in stats.items():
            lines.append(f"  · {k}：{v} 条")
        lines.append("")
    lines.append("可以换成本名再问，比如「关羽形态怎么解锁」「矛的第四形态」。")
    return "\n".join(lines)


def tool_stats(_args):
    d = api_get("/stats")
    if not d.get("ok"):
        return f"查询失败：{d.get('error')}"
    s = d["stats"]
    return (f"Hades 资料库：\n"
            f"· Hades I：{s['hades1']['text_entries']} 条文本 / "
            f"{s['hades1']['symbols']} 个代码符号 / {s['hades1']['files']} 个文件\n"
            f"· Hades II：{s['hades2']['text_entries']} 条文本 / "
            f"{s['hades2']['symbols']} 个代码符号 / {s['hades2']['files']} 个文件\n"
            f"· 术语表：{s.get('terms')} 条\n"
            f"· 语言：{', '.join(s.get('langs', []))}")


TOOLS = {
    "hades_search": {
        "fn": tool_search,
        "schema": {
            "name": "hades_search",
            "description": (
                "在《Hades》和《Hades II》的游戏源码与官方文本资料库中检索。"
                "**任何关于这两款游戏的问题都必须先调用本工具**，包括祝福/恩赐效果、"
                "角色资料、武器招式、数值机制、关卡区域、信物、成就、图鉴文案、剧情对话。"
                "支持中文提问（会自动映射到游戏内英文术语）。"
                "返回带 条目Id / 文件 / 原文 的证据，回答必须基于这些证据引用。"),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "问题或关键词，中英文均可"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"],
                             "description": "限定哪一代；不确定就不要传，会两作都查"},
                    "limit": {"type": "integer", "description": "返回条数，默认 6"},
                },
                "required": ["query"],
            },
        },
    },
    "hades_answer": {
        "fn": tool_answer,
        "schema": {
            "name": "hades_answer",
            "description": ("同 hades_search，但直接返回整理好的回答正文（含依据与引用）。"
                            "适合问题比较简单、不需要你二次加工时使用。"),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"]},
                    "limit": {"type": "integer"},
                },
                "required": ["query"],
            },
        },
    },
    "hades_entry": {
        "fn": tool_entry,
        "schema": {
            "name": "hades_entry",
            "description": "按游戏内文本条目 Id 精确取回全部语言原文（zh-CN/en/de/ja 等）。",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "description": "如 ZeusWeaponTrait"},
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
            "description": ("按标识符（表名/函数名/字段名）定位到 Lua 源码，返回 文件:行号 与上下文。"
                            "要解释具体机制、计算公式、判定条件时用它。"),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "identifier": {"type": "string", "description": "如 ZeusUpgrade、CalcDamage"},
                    "lines": {"type": "integer", "description": "上下文件数，默认 40"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"]},
                },
                "required": ["identifier"],
            },
        },
    },
    "hades_stats": {
        "fn": tool_stats,
        "schema": {
            "name": "hades_stats",
            "description": "资料库规模概览（条目数、代码符号数、支持语言）。",
            "inputSchema": {"type": "object", "properties": {}},
        },
    },
    "hades_recipe": {
        "fn": tool_recipe,
        "schema": {
            "name": "hades_recipe",
            "description": (
                "**【怎么解锁】专用工具**。回答「X 怎么解锁 / 怎么获得 / 需要什么条件」"
                "这类问题时优先用它——它已经替你把散落在多张表里的条件链展开好了"
                "（武器形态 → 需要的对话 → 那句对话自身的前置 → 具体数值门槛）。\n"
                "覆盖：两作全部武器形态（Aspect）的解锁条件。\n"
                "支持口语：'关羽形态怎么解锁'、'矛的第四形态'、'路西法'、'SpearSpinTravel'。\n"
                "注意：hades_search 只能查到『需要某个对话』，查不到那对话本身的前置条件；"
                "本工具能给出完整链条，所以解锁类问题必须用这个。"),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string",
                              "description": "形态名或描述，如 关羽形态 / 矛的第四形态 / SpearSpinTravel"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"]},
                },
                "required": ["query"],
            },
        },
    },
}


# ---------------------------------------------------------------- JSON-RPC
def send(msg):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(req):
    method = req.get("method")
    rid = req.get("id")
    params = req.get("params") or {}

    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "hades-kb", "version": "1.1.0"},
        }}
    if method in ("notifications/initialized", "notifications/cancelled"):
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
                    "error": {"code": -32602, "message": f"unknown tool: {name}"}}
        try:
            text = t["fn"](args)
            is_err = False
        except Exception as e:
            text = str(e)
            is_err = True
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "content": [{"type": "text", "text": text}],
            "isError": is_err}}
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
        try:
            resp = handle(req)
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": req.get("id"),
                    "error": {"code": -32603, "message": str(e)}}
        if resp is not None:
            send(resp)


if __name__ == "__main__":
    main()
