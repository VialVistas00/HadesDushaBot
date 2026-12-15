# -*- coding: utf-8 -*-
"""修 lookup：「杖1特攻」被当成「只问武器名」，返回了 hades1 的形态总表。
问句里带技能词（特攻/攻击/伤害…）说明问的是招式细节，不是「这武器有哪些形态」。
"""
import sys, io, os, shutil, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"D:\hades-kb\tools\recipe_lookup.py"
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


rep('''# 敌人/怪物词：问题里出现这些说明问的是敌人，不是武器形态
ENEMY_WORDS = ["手", "怪", "兵", "敌人", "头", "虫", "兽", "骑士", "卫兵", "Boss", "boss"]''',
    '''# 敌人/怪物词：问题里出现这些说明问的是敌人，不是武器形态
ENEMY_WORDS = ["手", "怪", "兵", "敌人", "头", "虫", "兽", "骑士", "卫兵", "Boss", "boss"]

# 招式/数值词：出现这些说明问的是某个招式的细节，不是「这武器有哪些形态」
MOVE_WORDS = ["特攻", "特殊", "普攻", "攻击", "投弹", "冲刺", "伤害",
              "效果", "数值", "倍率", "怎么打", "流派", "配装", "Build"]''',
    "1) 招式词表")

rep('''        # 只报了武器名、没报第几形态：给形态对照总表，让用户看到该武器全部 4 个形态。
        # 但「强弓手」「弓箭手」这类是敌人不是武器，不能抢（否则会拿武器表当敌人答案）。
        if not any(w in q for w in ENEMY_WORDS):''',
    '''        # 只报了武器名、没报第几形态：给形态对照总表，让用户看到该武器全部 4 个形态。
        # 两类不抢：
        #   1) 敌人/怪物名（强弓手、弓箭手）—— 拿武器表当敌人答案是错的
        #   2) 招式/数值问题（杖1特攻伤害）—— 问的是招式细节，不是形态清单
        if not any(w in q for w in ENEMY_WORDS) and not any(w in q for w in MOVE_WORDS):''',
    "2) 招式词排除")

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

bak = P + ".bak-moveword-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("[OK] 写回 | 备份", os.path.basename(bak), "| 字节", len(orig), "->", len(src))
