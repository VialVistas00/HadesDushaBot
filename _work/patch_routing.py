# -*- coding: utf-8 -*-
"""修三个层面的根因（本轮核心）：

1) hades_recipe 的 description 自称「怎么解锁专用工具」
   → bot 问「盾3特攻伤害」「盾2是哪个」时压根不会用它，转去翻源码，最后说"库里没写死编号"。
   实际 recipe_lib 里已有编号对照、数值、机制、敌人参数等大量非解锁内容。

2) tool_entry 只走 HTTP /entry（游戏文本原文），看不到 recipe_lib 里人工整理的编号与结论
   → 改成先查 recipe_lib 同 id 条目，有就返回完整答案；没有才退回原文。

3) CHALLENGE 缺「写反了」（用户 00:58:38 真质疑被漏检）。
"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
MCP = r"D:\hades-kb\tools\hades_kb_mcp.py"
SCAN = r"D:\hades-kb\tools\scan_gaps.py"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

# ============ 1) hades_kb_mcp.py ============
src = open(MCP, encoding="utf-8").read()
orig_mcp = src
report = []


def rep_mcp(old, new, label):
    global src
    n = src.count(old)
    if n != 1:
        report.append((label, "FAIL 匹配 %d 次" % n))
        return
    src = src.replace(old, new)
    report.append((label, "OK"))


# --- 1a) hades_recipe description 改写 ---
rep_mcp('''            "description": (
                "**【怎么解锁】专用工具**。回答「X 怎么解锁 / 怎么获得 / 需要什么条件」"
                "这类问题时优先用它——它已经替你把散落在多张表里的条件链展开好了"
                "（武器形态 → 需要的对话 → 那句对话自身的前置 → 具体数值门槛）。\\n"
                "覆盖：两作全部武器形态（Aspect）的解锁条件。\\n"
                "支持口语：'关羽形态怎么解锁'、'矛的第四形态'、'路西法'、'SpearSpinTravel'。\\n"
                "注意：hades_search 只能查到『需要某个对话』，查不到那对话本身的前置条件；"
                "本工具能给出完整链条，所以解锁类问题必须用这个。"),''',
    '''            "description": (
                "**【知识库条目速查 · 首选工具】**。下列任何一类问题都**先调它**，查不到再去翻源码：\\n"
                "· 编号/对照：盾2是哪一形态、剑4叫什么、六把武器的形态顺序\\n"
                "· 解锁条件：X 怎么解锁 / 怎么获得 / 需要什么前置（含完整条件链与对话）\\n"
                "· 数值：伤害、倍率、时间、血量、投盾数\\n"
                "  例如『杖1特攻伤害』『盾3特攻伤害』『纱线提升多少稀有度』『爱神特攻倍率』\\n"
                "· 机制/系统：双重祝福怎么出、武器形态界面怎么开、稀有度档位\\n"
                "· 敌人参数：强弓手血量、蓄力时长、躲掩体时间\\n"
                "· 误解纠正：『物理还是魔法』这类在数据层其实不存在的分类\\n"
                "输入可以是自然语言问题、形态名、编号、俗称或英文 TraitName。\\n"
                "**重要**：hades_entry 只返回游戏文本原文，看不到人工整理的编号与结论；"
                "hades_search 只做相似度检索。所以只要问题涉及**具体编号/数值/解锁**，"
                "必须先调本工具，不要直接去 hades_source 翻源码。"),''',
    "1) hades_recipe 描述改为「首选工具」")

# --- 1b) tool_entry 先查 recipe_lib ---
rep_mcp('''def tool_entry(args):
    eid = (args.get("id") or "").strip()
    if not eid:
        return "错误：id 不能为空。"
    params = {"id": eid}
    if args.get("game") in ("hades1", "hades2"):
        params["game"] = args["game"]
    d = api_get("/entry", params)''',
    '''def tool_entry(args):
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
        if _r and _r.get("id") == eid and (_r.get("answer") or _r.get("description")):
            return _rl_fmt(_r)
    except Exception:
        pass

    params = {"id": eid}
    if game:
        params["game"] = game
    d = api_get("/entry", params)''',
    "2) tool_entry 先查 recipe_lib")

print("=" * 72)
allok = True
for label, st in report:
    print("  [%s] %s" % (st, label))
    if not st.startswith("OK"):
        allok = False
if not allok:
    print("[!] MCP 文件有替换失败，中止")
    sys.exit(1)

try:
    compile(src, MCP, "exec")
    print("[OK] hades_kb_mcp.py 语法检查通过")
except SyntaxError as e:
    print("[FAIL] 语法错误:", e)
    sys.exit(1)

bak1 = MCP + ".bak-routing-" + TS
shutil.copy2(MCP, bak1)
open(MCP, "w", encoding="utf-8").write(src)
print("[OK] 写回 hades_kb_mcp.py | 备份", os.path.basename(bak1),
      "| 字节", len(orig_mcp), "->", len(src))

# ============ 2) scan_gaps.py: CHALLENGE 加「写反了」 ============
s2 = open(SCAN, encoding="utf-8").read()
old2 = '''    "讲错了", "搞反了", "说反了",'''
new2 = '''    "讲错了", "搞反了", "说反了", "写反了", "标反了", "顺序反了",'''
n2 = s2.count(old2)
print()
if n2 != 1:
    print("[FAIL] scan_gaps 替换匹配 %d 次" % n2)
    sys.exit(1)
s2 = s2.replace(old2, new2)
try:
    compile(s2, SCAN, "exec")
    print("[OK] scan_gaps.py 语法检查通过")
except SyntaxError as e:
    print("[FAIL]", e)
    sys.exit(1)
bak2 = SCAN + ".bak-writeflip-" + TS
shutil.copy2(SCAN, bak2)
open(SCAN, "w", encoding="utf-8").write(s2)
print("[OK] 写回 scan_gaps.py | 备份", os.path.basename(bak2))
print("=" * 72)
