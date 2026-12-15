#!/usr/bin/env python3
# 直接在服务器上就地修复 hades_kb_mcp.py 的 tool_recipe 函数
import re, sys

p = '/opt/hades-kb/tools/hades_kb_mcp.py'
s = open(p, encoding='utf-8').read()

old_block = '''def tool_recipe(args):
    """解锁配方：查静态预生成的 recipe_lib.json（不做重计算）。"""
    q = (args.get("query") or args.get("q") or "").strip()
    if not q:
        return "错误：query 不能为空。"
    game = args.get("game")
    if game not in ("hades1", "hades2"):
        game = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from recipe_lookup import lookup, format_recipe, list_all
    except Exception as e:
        return f"配方模块不可用：{e}"

    r = lookup(q, game=game)
    if r:
        return format_recipe(r)

    items = list_all(game)
    if not items:
        return "配方库为空，请检查 /opt/hades-kb/index/recipe_lib.json。"
    lines = [f"没有找到「{q}」对应的武器形态解锁配方。",
             "", "当前配方库收录的形态："]
    for x in items:
        lines.append(f"  · {x['title']}（{x['weapon']} 第 {x['index']} 形态，{x['id']}）")
    lines.append("")
    lines.append("可以换成本名再问，比如「关羽形态怎么解锁」。")
    return "\\n".join(lines)
'''

new_block = '''def tool_recipe(args):
    """解锁配方：查静态预生成的 recipe_lib.json（不做重计算）。"""
    q = (args.get("query") or args.get("q") or "").strip()
    if not q:
        return "错误：query 不能为空。"
    game = args.get("game")
    if game not in ("hades1", "hades2"):
        game = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from recipe_lookup import lookup, format_recipe, kind_summary
    except Exception as e:
        return f"配方模块不可用：{e}"

    r = lookup(q, game=game)
    if r:
        return format_recipe(r)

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
    return "\\n".join(lines)
'''

if old_block not in s:
    print("[FAIL] 未匹配到旧代码块")
    # 打印实际内容便于调试
    i = s.find('def tool_recipe')
    print(repr(s[i:i+900]))
    sys.exit(1)

s = s.replace(old_block, new_block)
open(p, 'w', encoding='utf-8').write(s)
print("[OK] tool_recipe 已就地修复")
print("   list_all 残留:", s.count('list_all'))
print("   kind_summary 出现:", s.count('kind_summary'))
