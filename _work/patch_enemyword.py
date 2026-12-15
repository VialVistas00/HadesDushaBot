# -*- coding: utf-8 -*-
"""修 lookup：问「强弓手」这类敌人名时，别被武器字吸走返回形态总表。
上一轮加的「只问武器名→返回总表」对含「弓/盾/矛」的敌人名误伤。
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


# 1) 加敌人词表（放在 KIND_WORDS 之前）
rep("KIND_WORDS = [",
    '''# 敌人/怪物词：问题里出现这些说明问的是敌人，不是武器形态
ENEMY_WORDS = ["手", "怪", "兵", "敌人", "头", "虫", "兽", "骑士", "卫兵", "Boss", "boss"]

KIND_WORDS = [''',
    "1) 敌人词表")

# 2) 只问武器名分支加排除
rep('''        # 只报了武器名、没报第几形态：给形态对照总表，让用户看到该武器全部 4 个形态
        for r in items:
            if r.get("id") == "aspect_map_all":
                return r''',
    '''        # 只报了武器名、没报第几形态：给形态对照总表，让用户看到该武器全部 4 个形态。
        # 但「强弓手」「弓箭手」这类是敌人不是武器，不能抢（否则会拿武器表当敌人答案）。
        if not any(w in q for w in ENEMY_WORDS):
            for r in items:
                if r.get("id") == "aspect_map_all":
                    return r''',
    "2) 敌人词排除")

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

bak = P + ".bak-enemyword-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("[OK] 写回 | 备份", os.path.basename(bak), "| 字节", len(orig), "->", len(src))
