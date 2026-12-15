# -*- coding: utf-8 -*-
"""修 scan_gaps 的 C 类误报（第二例）：
「影之刃0能跟仁王一行就不错了」—— 「不错了」里含「错了」被当成用户质疑。
实际是另一个群在闲聊别的游戏，bot 一条都没回。

修法：去掉裸「错了」，改成带上下文的（你错了/说错了/答错了…），
并在负向词里加「不错/不赖/挺好/还行」。
"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\tools\scan_gaps.py"
TS = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

src = open(P, encoding="utf-8").read()
orig = src
report = []


def rep(old, new, label):
    global src
    n = src.count(old)
    if n != 1:
        report.append((label, "FAIL 匹配 %d 次" % n))
        return
    src = src.replace(old, new)
    report.append((label, "OK"))


# ---- 1) CHALLENGE 去掉裸「错了」 ----
rep('''CHALLENGE = [
    "还是没有", "还是有", "没有啊", "不对", "错了", "弄混", "搞错",''',
    '''CHALLENGE = [
    # 裸「错了」太宽：「不错了」「就不错了」都会命中（23:22 那次误报就是它）
    # 只保留带上下文的质疑用法
    "还是没有", "还是有", "没有啊", "不对", "弄混", "搞错",
    "你错了", "说错了", "答错了", "写错了", "弄错了", "算错了",
    "讲错了", "搞反了", "说反了",''',
    "1) CHALLENGE 去掉裸「错了」")

# ---- 2) 负向词加「不错」系列 ----
rep('''CHALLENGE_NEG = [
    "欠我", "欠你", "几瓶酒", "瓶酒", "哈哈", "嘿嘿", "嘻嘻", "开玩笑",
    "逗你", "夸你", "喜欢你", "嫁给我", "睡你", "吃了吗",
]''',
    '''CHALLENGE_NEG = [
    "欠我", "欠你", "几瓶酒", "瓶酒", "哈哈", "嘿嘿", "嘻嘻", "开玩笑",
    "逗你", "夸你", "喜欢你", "嫁给我", "睡你", "吃了吗",
    # 「不错 / 不赖」是夸，不是质疑（影之刃那条就是「就不错了」）
    "不错", "不赖", "挺好", "还行", "蛮好", "好评",
    # 明显在聊别的游戏/生活话题，跟 Hades 无关
    "影之刃", "仁王", "黑神话", "只狼", "红色沙漠", "艾尔登",
]''',
    "2) 负向词加不错/不赖 + 其它游戏名")

print("=" * 70)
allok = True
for label, st in report:
    print("  [%s] %s" % (st, label))
    if not st.startswith("OK"):
        allok = False
print("=" * 70)
if not allok:
    sys.exit(1)

try:
    compile(src, P, "exec")
    print("[OK] 语法检查通过")
except SyntaxError as e:
    print("[FAIL]", e)
    sys.exit(1)

bak = P + ".bak-neglex-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("[OK] 写回 | 备份", os.path.basename(bak), "| 字节", len(orig), "->", len(src))
