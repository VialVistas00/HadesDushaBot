# -*- coding: utf-8 -*-
"""修 bot preset 的工具路由（v2：按实际 CRLF 换行 + 6 空格缩进）。

问题：agent.cordis.yml 三处把「数值」类路由给 hades_search，
      hades_recipe（人工整理、带编号与结论）只在「怎么解锁」时用；
      第 221 行还鼓励「取不到就用 hades_source 自救」，
      于是 bot 宁愿翻 20 次源码，也不先查一次 recipe。
"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
FP = r"C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

# 读原始字节，统一成 LF 处理，写回时还原 CRLF
raw_bytes = open(FP, "rb").read()
had_crlf = b"\r\n" in raw_bytes
src = raw_bytes.decode("utf-8").replace("\r\n", "\n")
orig_len = len(src)
report = []


def rep(old, new, label):
    global src
    n = src.count(old)
    if n != 1:
        report.append((label, "FAIL 匹配 %d 次" % n))
        return False
    src = src.replace(old, new)
    report.append((label, "OK"))
    return True


I6 = " " * 6
I8 = " " * 8

# ---------- A. 第一段：数值类改走 hades_recipe ----------
A_old = (I6 + "- 问「是什么 / 效果 / 数值 / 有什么用」\n"
         + I8 + "→ 用 mcp__hades-kb__hades_search")
A_new = (I6 + "- 问「是什么 / 效果 / 数值 / 编号 / 倍率 / 有什么用」\n"
         + I8 + "→ **先用 mcp__hades-kb__hades_recipe**\n"
         + I8 + "  数值、倍率、形态编号（盾2是哪一形态）、敌人血量与攻击前摇、\n"
         + I8 + "  系统机制（双重祝福怎么出、形态界面怎么开）都已人工整理进这个库，带源码行号。\n"
         + I8 + "  典型：「杖1特攻伤害」「盾3特攻的伤害」「爱神特攻倍率」「强弓手射几箭」\n"
         + I8 + "        「火炬特技吃不吃攻速」「盾2是哪个形态」。\n"
         + I8 + "  它明确说没收录，才退回 mcp__hades-kb__hades_search。")
rep(A_old, A_new, "A) 第一段：数值类改走 hades_recipe")

# ---------- B. 自救改三步 ----------
B_old = (I6 + "【遇到「取不到数据」时必须用 hades_source 自救】\n"
         + I6 + "**禁止说「这块数据取不到 / 原文没写 / 资料库缺失」然后结束。**\n"
         + I6 + "这句话本身说明你还没用对工具。")
B_new = (I6 + "【说「取不到」之前，必须按顺序试完这三步】\n"
         + I6 + "1. mcp__hades-kb__hades_recipe 查一遍\n"
         + I6 + "   人工整理的条目（编号/数值/倍率/机制/敌人参数）在这里，不在源码里。\n"
         + I6 + "2. mcp__hades-kb__hades_search 换个说法再查一遍\n"
         + I6 + "3. 仍然没有，才用 hades_source 翻源码自救（见下面四种模式）\n"
         + I6 + "\n"
         + I6 + "**禁止在没走完前两步时就说「这块数据取不到 / 原文没写 / 资料库缺失」。**\n"
         + I6 + "特别是「编号」「伤害数值」「倍率」「蓄力时长」这类——先去 recipe 查。")
rep(B_old, B_new, "B) 自救改成三步顺序")

# ---------- C. 工具分工 1/2 条 ----------
C_old = (I6 + "1. mcp__hades-kb__hades_recipe —— **「怎么解锁 / 怎么获得 / 需要什么条件」先用这个**。\n"
         + I6 + "   它已经把散落在多张表里的条件链展开好了（武器形态 → 需要的对话 → 那句对话\n"
         + I6 + "   自身的前置条件 → 具体数值门槛）。\n"
         + I6 + "   典型问题：「关羽形态怎么解锁」「矛的第四形态」「路西法怎么开」「贝奥武夫形态」。\n"
         + I6 + "   口语、本名、英文 Id 都能查。\n"
         + I6 + "2. mcp__hades-kb__hades_search —— 查「是什么 / 效果 / 数值 / 台词 / 剧情」。")
C_new = (I6 + "1. mcp__hades-kb__hades_recipe —— **解锁 / 数值 / 编号 / 机制，都先用这个**。\n"
         + I6 + "   它不只是解锁工具，人工整理过的条目里还有：\n"
         + I6 + "   · 武器形态编号（盾2=卡俄斯、盾3=宙斯、剑4=亚瑟…）\n"
         + I6 + "   · 数值结论（伤害、倍率、蓄力时长、敌人血量与攻击前摇）\n"
         + I6 + "   · 系统机制（双重祝福怎么出、武器形态界面开启条件）\n"
         + I6 + "   · 常见误解纠正（例如「物理还是魔法」这种数据层不存在的分类）\n"
         + I6 + "   解锁类它还会把条件链展开到 3 层，带 NPC 原话。\n"
         + I6 + "   典型问题：「关羽形态怎么解锁」「矛的第四形态」「路西法怎么开」\n"
         + I6 + "             「杖1特攻伤害」「盾3特攻的伤害」「爱神特攻倍率」「强弓手射几箭」。\n"
         + I6 + "   口语、本名、编号、英文 Id（如 WeaponTorchSpecial）都能查。\n"
         + I6 + "2. mcp__hades-kb__hades_search —— 查「台词 / 剧情 / 原文片段」这类需要检索的。\n"
         + I6 + "   ⚠️ **数值、倍率、编号、敌人参数不归它**——那些已整理进 hades_recipe，\n"
         + I6 + "   先去 recipe 查；它没收录才用这个。")
rep(C_old, C_new, "C) 工具分工 1/2 条重写")

# ---------- D. 编号问题专项提示 ----------
D_old = I6 + "⚠️ 特别注意：**解锁类问题不要只用 hades_search**。"
D_new = (I6 + "⚠️ 特别注意：**问形态编号（盾2/盾3/剑4 是哪个）时，一定要用 hades_recipe**。\n"
         + I6 + "它会直接返回「盾2 = 混沌之盾第二形态「卡俄斯形态」」这种带编号的标题；\n"
         + I6 + "hades_entry 只返回游戏文本原文，看不到编号，拿它回答编号问题必错。\n"
         + I6 + "历史教训：曾把盾2/盾3 说反，还回「库里没写死编号」——库里写死了，是工具没用对。\n"
         + I6 + "\n"
         + I6 + "⚠️ 特别注意：**解锁类问题不要只用 hades_search**。")
rep(D_old, D_new, "D) 加编号问题专项提示")

print("=" * 76)
allok = True
for label, st in report:
    print("  [%s] %s" % (st, label))
    if not st.startswith("OK"):
        allok = False
print("=" * 76)

if not allok:
    print("[!] 有替换失败，未写入")
    sys.exit(1)

bak = FP + ".bak-routing-" + TS
shutil.copy2(FP, bak)
out = src.replace("\n", "\r\n") if had_crlf else src
open(FP, "wb").write(out.encode("utf-8"))
print("备份:", os.path.basename(bak))
print("[OK] 写回 | 字符数 %d -> %d | 保持 CRLF=%s" % (orig_len, len(src), had_crlf))
