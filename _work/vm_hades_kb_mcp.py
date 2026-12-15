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
import json
import os, os, sys, re, urllib.request, urllib.parse, urllib.error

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
    game = args.get("game")
    if game not in ("hades1", "hades2"):
        game = None

    # 先查人工整理的配方条目：那边才有编号（盾2/盾3）、数值与结论。
    # 只认 id 完全相同的，避免把别的条目当成它。
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from recipe_lookup import lookup as _rl_lookup, format_recipe as _rl_fmt
        _r = _rl_lookup(eid, game=game)
        # 命中条件：条目 id 与 eid 相同，或 eid 精确出现在该条目的 aliases 里
        # （后者让 tool_entry("WeaponTorchSpecial") 也能拿到 h2_torch_special 这种人工条目）
        if _r:
            _same = _r.get("id") == eid
            _alias = eid in (_r.get("aliases") or [])
            if (_same or _alias) and (_r.get("answer") or _r.get("description")):
                return _rl_fmt(_r)
    except Exception:
        pass

    params = {"id": eid}
    if game:
        params["game"] = game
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



DIALOGS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "index", "dialogs.json")
_dialogs_cache = None


def _load_dialogs():
    global _dialogs_cache
    if _dialogs_cache is None:
        try:
            import json as _json
            with open(DIALOGS_PATH, encoding="utf-8") as f:
                _dialogs_cache = _json.load(f)
        except Exception:
            _dialogs_cache = {}
    return _dialogs_cache


def _fmt_dialog_event(ev, items, limit=8):
    """把一段对话格式化成「谁：说了什么」。"""
    out = []
    shown = 0
    for it in items:
        if shown >= limit:
            out.append("  ……（这段对话还有更多台词）")
            break
        sp = it.get("speaker") or "旁白"
        out.append(f"  {sp}：{it.get('text','')}")
        shown += 1
    return out


def tool_dialog(args):
    """按 Event 名或关键词找 NPC 原话。"""
    q = (args.get("query") or args.get("q") or "").strip()
    if not q:
        return "错误：query 不能为空。"

    dialogs = _load_dialogs()
    if not dialogs:
        return "对话数据不可用（index/dialogs.json 缺失）。"

    game = args.get("game")
    limit = int(args.get("limit") or 8)

    # 1) 精确 Event 名
    if q in dialogs:
        items = dialogs[q]
        lines = [f"【对话 {q}】"]
        lines.extend(_fmt_dialog_event(q, items, limit))
        return "\n".join(lines)

    # 2) 模糊匹配 Event 名
    ql = q.lower()
    hits = [ev for ev in dialogs if ql in ev.lower()]
    if hits:
        lines = [f"匹配到 {len(hits)} 段对话：", ""]
        for ev in hits[:3]:
            lines.append(f"【{ev}】")
            lines.extend(_fmt_dialog_event(ev, dialogs[ev], 5))
            lines.append("")
        return "\n".join(lines)

    # 3) 按台词内容搜（找谁说了含关键词的话）
    content_hits = []
    for ev, items in dialogs.items():
        for it in items:
            if q in (it.get("text") or ""):
                content_hits.append((ev, it))
                break
        if len(content_hits) >= 8:
            break
    if content_hits:
        lines = [f"有 {len(content_hits)} 段对话里提到了「{q}」：", ""]
        for ev, it in content_hits[:5]:
            sp = it.get("speaker") or "旁白"
            lines.append(f"  {sp}：{it.get('text','')}")
            lines.append(f"    （对话：{ev}）")
            lines.append("")
        return "\n".join(lines)

    return (f"对话库里没找到「{q}」。\n"
            f"可以试试：NPC 名字（如 Nyx / Achilles / 墨盖拉）、"
            f"对话关键词（如 GuanYu、Arthur），或直接用中文搜台词内容。")



# ══════════════════════════════════════════════════════════════════
# hades_source —— 让 Bot 直接分析游戏源码（只读）
# ══════════════════════════════════════════════════════════════════
SR_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw")


def _scripts_dir(game):
    g = game if game in ("hades1", "hades2") else "hades1"
    return os.path.join(SR_ROOT, g, "Scripts")


def _iter_lua(game):
    d = _scripts_dir(game)
    if not os.path.isdir(d):
        return
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".lua"):
            yield fn, os.path.join(d, fn)


def _read(path):
    try:
        return open(path, encoding="utf-8", errors="ignore").read()
    except Exception:
        return ""


def _extract_block(text, identifier):
    """提取 `identifier = {...}` 或 `function identifier(...)...end` 的完整块。"""
    # 表形式
    m = re.search(r"^\s*" + re.escape(identifier) + r"\s*=\s*$", text, re.M)
    if m:
        start = m.start()
        # 找到后面第一个 {
        b = text.find("{", m.end() - 1)
        if b < 0:
            return None
        depth = 0
        i = b
        while i < len(text):
            ch = text[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start: i + 1]
            i += 1
        return None

    # 单行赋值 identifier = { ... }
    m = re.search(r"^\s*" + re.escape(identifier) + r"\s*=\s*\{", text, re.M)
    if m:
        start = m.start()
        b = text.find("{", m.end() - 1)
        depth = 0
        i = b
        while i < len(text):
            ch = text[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start: i + 1]
            i += 1
        return None

    # 函数形式
    m = re.search(r"^\s*function\s+" + re.escape(identifier) + r"\b", text, re.M)
    if m:
        start = m.start()
        # 配平 do/end（粗略：数 function/if/for/while 与 end）
        i = m.end()
        depth = 1
        for mm in re.finditer(r"\b(function|if|for|while|do|end)\b", text[i:]):
            kw = mm.group(1)
            if kw in ("function", "if", "for", "while", "do"):
                depth += 1
            else:
                depth -= 1
                if depth <= 0:
                    endp = i + mm.end()
                    return text[start: endp]
        return None
    return None


def _parse_lua_value(v):
    """把 Lua 字面量转成 Python 值（尽力而为）。"""
    v = v.strip()
    if re.fullmatch(r"-?\d+\.?\d*", v):
        return float(v) if "." in v else int(v)
    if v in ("true", "false"):
        return v == "true"
    if v.startswith('"') and v.endswith('"'):
        return v[1:-1]
    return v


def _lua_path_lookup(block, path):
    """按路径抽字段，如 RarityLevels.Rare.MinMultiplier。"""
    parts = [p for p in path.split(".") if p]
    cur = block
    for part in parts:
        m = re.search(
            r"\b" + re.escape(part) + r"\s*=\s*(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|[^,\n\}]+)",
            cur,
        )
        if not m:
            return None, "路径断裂：找不到 %s" % part
        cur = m.group(1)
    return _parse_lua_value(cur), None


def tool_source(args):
    """源码分析：find / block / trace / extract 四种模式。"""
    mode = (args.get("mode") or "find").strip()
    q = (args.get("query") or "").strip()
    game = args.get("game") or "hades1"
    if game not in ("hades1", "hades2"):
        game = "hades1"
    ctx = int(args.get("context") or 3)
    limit = int(args.get("limit") or 20)

    if not q:
        return "错误：query 不能为空。"

    d = _scripts_dir(game)
    if not os.path.isdir(d):
        return "源码目录不存在：%s" % d

    # ── find：全文搜关键词 ────────────────────────────────────────
    if mode == "find":
        out = []
        total = 0
        for fn, fp in _iter_lua(game):
            text = _read(fp)
            if q not in text:
                continue
            lines = text.split("\n")
            for i, l in enumerate(lines):
                if q in l:
                    total += 1
                    if len(out) < limit:
                        out.append("── %s:%d ──" % (fn, i + 1))
                        lo = max(0, i - ctx)
                        hi = min(len(lines), i + ctx + 1)
                        for j in range(lo, hi):
                            mark = ">>" if j == i else "  "
                            out.append("%s %5d| %s" % (mark, j + 1, lines[j].rstrip()[:160]))
                        out.append("")
        if not out:
            return "在 %s/Scripts 里没有找到「%s」。" % (game, q)
        head = "在 %s/Scripts 找到 %d 处（显示前 %d 处）\n\n" % (game, total, min(limit, total))
        return head + "\n".join(out)

    # ── block：提取完整块 ────────────────────────────────────────
    if mode == "block":
        for fn, fp in _iter_lua(game):
            text = _read(fp)
            if q not in text:
                continue
            blk = _extract_block(text, q)
            if blk:
                ln = text[: text.find(q)].count("\n") + 1
                return "== %s:%d  %s ==\n\n%s" % (fn, ln, q, blk[:6000])
        return "没有在 %s/Scripts 找到块定义「%s」。" % (game, q)

    # ── trace：追调用链 ─────────────────────────────────────────
    if mode == "trace":
        out = []
        # 定义点
        defs = []
        calls = []
        for fn, fp in _iter_lua(game):
            text = _read(fp)
            if q not in text:
                continue
            lines = text.split("\n")
            for i, l in enumerate(lines):
                if re.search(r"\bfunction\s+" + re.escape(q) + r"\b", l):
                    defs.append("%s:%d  定义  %s" % (fn, i + 1, l.strip()[:130]))
                elif re.search(re.escape(q) + r"\s*\(", l) and not l.strip().startswith("--"):
                    calls.append("%s:%d  调用  %s" % (fn, i + 1, l.strip()[:130]))
        if defs:
            out.append("【定义】")
            out.extend("  " + x for x in defs[:5])
            out.append("")
        if calls:
            out.append("【调用点（共 %d 处）】" % len(calls))
            out.extend("  " + x for x in calls[:limit])
        if not defs and not calls:
            return "没有找到「%s」的定义或调用。" % q
        return "\n".join(out)

    # ── extract：按路径抽字段 ───────────────────────────────────
    if mode == "extract":
        # query 格式：标识符::路径  例如 AphroditeSecondaryTrait::RarityLevels
        if "::" in q:
            ident, path = q.split("::", 1)
        else:
            ident, path = q, ""
        for fn, fp in _iter_lua(game):
            text = _read(fp)
            if ident not in text:
                continue
            blk = _extract_block(text, ident)
            if not blk:
                continue
            ln = text[: text.find(ident)].count("\n") + 1
            if not path:
                return "== %s:%d  %s ==\n\n%s" % (fn, ln, ident, blk[:5000])
            val, err = _lua_path_lookup(blk, path)
            if err:
                return "%s:%d  %s\n路径 %s 抽取失败：%s\n\n块内容：\n%s" % (
                    fn, ln, ident, path, err, blk[:2000])
            return "%s:%d  %s.%s = %r" % (fn, ln, ident, path, val)
        return "没有找到「%s」。" % ident

    return "未知模式：%s（支持 find / block / trace / extract）" % mode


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
    "hades_dialog": {
        "fn": tool_dialog,
        "schema": {
            "name": "hades_dialog",
            "description": (
                "查 NPC 的原话台词。"
                "**回答涉及剧情、NPC 许愿、角色对话时必须用这个工具**，"
                "直接把 NPC 说的话念给对方，不要报内部代码名（如 NyxRevealsArthurAspect01）。"
                "可以按 Event 名查（GuanYu / Arthur / NyxReveals）、"
                "按 NPC 名查（Nyx / Achilles / Megaera / 墨盖拉），"
                "也可以按中文台词内容搜。返回「角色：台词」形式。"),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Event 名 / NPC 名 / 台词关键词"},
                    "limit": {"type": "integer", "description": "每段对话显示几行，默认 8"},
                },
                "required": ["query"],
            },
        },
    },
    "hades_source": {
        "fn": tool_source,
        "schema": {
            "name": "hades_source",
            "description": (
                "**直接分析游戏 Lua 源码**，用于 hades_search / hades_code 给不出完整答案时自救。"
                "四种模式："
                "find（全文搜关键词，返回文件:行号+上下文）、"
                "block（提取完整的表/函数定义块，花括号自动配平）、"
                "trace（追某函数的定义点和所有调用点）、"
                "extract（按路径抽字段，如 'AphroditeSecondaryTrait::RarityLevels.Rare.MinMultiplier'）。"
                "当遇到『取不到数据』『原文没写』时，用这个工具自己挖，不要放弃。"),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "mode": {"type": "string", "enum": ["find", "block", "trace", "extract"],
                             "description": "模式，默认 find"},
                    "query": {"type": "string",
                              "description": "关键词 / 标识符 / '标识符::路径'"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"],
                             "description": "默认 hades1"},
                    "context": {"type": "integer", "description": "find 模式上下文行数，默认 3"},
                    "limit": {"type": "integer", "description": "返回数量上限，默认 20"},
                },
                "required": ["query"],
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
                "**【知识库条目速查 · 首选工具】**。下列任何一类问题都**先调它**，查不到再去翻源码：\n"
                "· 编号/对照：盾2是哪一形态、剑4叫什么、六把武器的形态顺序\n"
                "· 解锁条件：X 怎么解锁 / 怎么获得 / 需要什么前置（含完整条件链与对话）\n"
                "· 数值：伤害、倍率、时间、血量、投盾数\n"
                "  例如『杖1特攻伤害』『盾3特攻伤害』『纱线提升多少稀有度』『爱神特攻倍率』\n"
                "· 机制/系统：双重祝福怎么出、武器形态界面怎么开、稀有度档位\n"
                "· 敌人参数：强弓手血量、蓄力时长、躲掩体时间\n"
                "· 误解纠正：『物理还是魔法』这类在数据层其实不存在的分类\n"
                "输入可以是自然语言问题、形态名、编号、俗称或英文 TraitName。\n"
                "**重要**：hades_entry 只返回游戏文本原文，看不到人工整理的编号与结论；"
                "hades_search 只做相似度检索。所以只要问题涉及**具体编号/数值/解锁**，"
                "必须先调本工具，不要直接去 hades_source 翻源码。"),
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
