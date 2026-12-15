# -*- coding: utf-8 -*-
"""把 hades_mine 注册进 VM 上的 hades_kb_mcp.py（备份 + 插入 + 语法校验）。"""
import os, py_compile, shutil, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TARGET = r'D:\hades-kb\tools\hades_kb_mcp.py'

TOOL_FN = '''
def tool_mine(args):
    """兜底深挖：一次调用里完成 检索 → 提候选 → 读源码 → 多跳追踪 → 抽字段 → 落库。"""
    q = (args.get("query") or args.get("q") or "").strip()
    if not q:
        return "错误：query 不能为空。"
    game = args.get("game")
    if game not in ("hades1", "hades2"):
        game = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from mine import mine, format_mine
    except Exception as e:
        return "深挖模块不可用：%s（检查 D:\\\\hades-kb\\\\tools\\\\mine.py）" % e
    r = mine(q, game=game, want_save=bool(args.get("save", True)))
    return format_mine(r)


'''

TOOL_ENTRY = '''    "hades_mine": {
        "fn": tool_mine,
        "schema": {
            "name": "hades_mine",
            "description": (
                "【兜底深挖 · 查不到就用它】在一个调用里走完：混合检索 → 提候选标识符 → "
                "读 Lua 源码块 → 顺 InheritFrom 和字符串引用多跳追踪 → 抽数值字段 → "
                "给出带文件名+行号的结论，并把结论落库（下次同样的问题直接命中）。"
                "凡是问具体数值/倍率/判定条件，而 hades_recipe 和 hades_search 都没给出数字时，"
                "必须调它，不要在只查了一两次之后就回答「不知道」。"
                "它返回的「挖过哪里」即使没挖到东西也要念给玩家（查过哪些文件、还差什么）。"),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "原问题，中英文均可"},
                    "game": {"type": "string", "enum": ["hades1", "hades2"]},
                    "save": {"type": "boolean", "description": "是否把挖到的结论落库，默认 true"},
                },
                "required": ["query"],
            },
        },
    },
'''

src = open(TARGET, encoding='utf-8').read()
if 'def tool_mine' in src:
    print('已经注册过，跳过插入')
else:
    bak = TARGET + '.bak-mine-' + time.strftime('%Y%m%d-%H%M%S')
    shutil.copy2(TARGET, bak)
    print('备份 ->', os.path.basename(bak))

    # 1) 在 tool_stats 前插函数
    anchor = 'def tool_stats(_args):'
    assert anchor in src, '找不到 tool_stats 锚点'
    src = src.replace(anchor, TOOL_FN.lstrip('\n') + anchor, 1)

    # 2) 在 TOOLS 字典开头插工具条目
    anchor2 = 'TOOLS = {\n'
    assert anchor2 in src, '找不到 TOOLS 锚点'
    src = src.replace(anchor2, anchor2 + TOOL_ENTRY, 1)

    open(TARGET, 'w', encoding='utf-8', newline='\n').write(src)
    print('已插入 tool_mine 与 TOOLS 条目')

# 3) 语法校验
try:
    py_compile.compile(TARGET, doraise=True)
    print('语法校验 OK')
except Exception as e:
    print('语法校验失败:', e)
    sys.exit(1)

# 4) 确认
src = open(TARGET, encoding='utf-8').read()
print('包含 def tool_mine :', 'def tool_mine' in src)
print('包含 "hades_mine" :', '"hades_mine":' in src)
import re
print('工具总数:', len(re.findall(r'^    "hades_[a-z_]+":', src, re.M)))
