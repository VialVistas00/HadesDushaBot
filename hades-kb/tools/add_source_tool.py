# -*- coding: utf-8 -*-
"""为 hades_kb_mcp.py 增加 hades_source 工具：让 Bot 自己分析游戏源码。

解决的核心问题：
  Bot 反复说「这类数据取不到」，因为它只有 hades_code（按标识符取片段），
  无法自己追调用链、解析 Lua 表、算数值。

新工具 hades_source 提供四种能力：
  1. find       —— 在源码里全文搜关键词，返回 文件:行号 + 上下文
  2. block      —— 给定标识符，提取完整的 Lua 表/函数块（花括号配平）
  3. trace      —— 追调用链：给函数名，返回所有调用点和定义点
  4. extract    —— 从指定块里按路径抽字段（如 RarityLevels.Rare.MinMultiplier）

全部只读，不做写操作。
"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "hades_kb_mcp.py")
src = open(P, encoding="utf-8").read()

if "hades_source" in src:
    print("[SKIP] hades_source 已存在")
    raise SystemExit(0)

NEW = r'''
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


'''

anchor = "def tool_stats(_args):"
if anchor in src:
    src = src.replace(anchor, NEW + anchor, 1)
    print("[OK] 插入 tool_source")
else:
    print("[!] 找不到 tool_stats 锚点")
    raise SystemExit(1)

# 注册到 TOOLS
entry = '''    "hades_source": {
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
'''

anchor2 = '    "hades_stats": {'
if anchor2 in src:
    src = src.replace(anchor2, entry + anchor2, 1)
    print("[OK] 注册 hades_source 到 TOOLS")
else:
    print("[!] TOOLS 锚点未找到")
    raise SystemExit(1)

bak = P + ".bak-source-" + time.strftime("%Y%m%d-%H%M%S")
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("[OK] 已写回，备份 %s" % os.path.basename(bak))
print("     大小 %d 字节" % os.path.getsize(P))
