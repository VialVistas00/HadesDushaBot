# -*- coding: utf-8 -*-
"""给 hades_kb_mcp.py 增加 hades_dialog 工具：直接返回 NPC 原话。

需求：回答时不要用内部代码名（如 NyxRevealsArthurAspect01），要给出 NPC 说的话。
数据：index/dialogs.json（4240 个 Event / 6949 条中文台词）
"""
import os
import re
import shutil
import time

KB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(KB, "tools", "hades_kb_mcp.py")
src = open(P, encoding="utf-8").read()

# ── 1. 插入 tool_dialog 函数（放在 tool_stats 之前）───────────────────────
new_fn = '''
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
        return "\\n".join(lines)

    # 2) 模糊匹配 Event 名
    ql = q.lower()
    hits = [ev for ev in dialogs if ql in ev.lower()]
    if hits:
        lines = [f"匹配到 {len(hits)} 段对话：", ""]
        for ev in hits[:3]:
            lines.append(f"【{ev}】")
            lines.extend(_fmt_dialog_event(ev, dialogs[ev], 5))
            lines.append("")
        return "\\n".join(lines)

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
        return "\\n".join(lines)

    return (f"对话库里没找到「{q}」。\\n"
            f"可以试试：NPC 名字（如 Nyx / Achilles / 墨盖拉）、"
            f"对话关键词（如 GuanYu、Arthur），或直接用中文搜台词内容。")


'''

anchor = "def tool_stats(_args):"
if anchor in src:
    src = src.replace(anchor, new_fn + anchor, 1)
    print("[OK] 插入 tool_dialog 函数")
else:
    print("[!] 找不到 tool_stats 锚点")

# ── 2. 在 TOOLS 字典里注册 ────────────────────────────────────────────────
tool_entry = '''    "hades_dialog": {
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
'''

anchor2 = '    "hades_stats": {'
if anchor2 in src:
    src = src.replace(anchor2, tool_entry + anchor2, 1)
    print("[OK] 注册 hades_dialog 到 TOOLS")
else:
    # 退而求其次：插到 TOOLS 开头
    anchor3 = "TOOLS = {\n"
    src = src.replace(anchor3, anchor3 + tool_entry, 1)
    print("[OK] 注册到 TOOLS 开头")

# ── 3. 确认 os 已导入 ────────────────────────────────────────────────────
if "import os" not in src.split("\n\n")[0]:
    if "\nimport os" not in src[:2000]:
        src = src.replace("import json", "import json\nimport os", 1)
        print("[i] 补 import os")

bak = P + ".bak-dialog-" + time.strftime("%Y%m%d-%H%M%S")
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print(f"[OK] 已写回，备份 {os.path.basename(bak)}")
