# -*- coding: utf-8 -*-
"""对 13 条推脱归类出的 9 个问题，实测当前库里能不能答。
能答 = 这条推脱是历史遗留（修复前发生）；不能答 = 本轮真缺口。
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import recipe_lookup as R

GROUPS = [
    ("1 矛2解锁",        ["矛2怎么解锁", "阿喀琉斯形态怎么解锁", "矛2", "阿喀琉斯形态"]),
    ("2 形态界面怎么开",  ["形态界面怎么开", "武器形态界面", "武器形态界面怎么解锁"]),
    ("3 卡戎好感上限",    ["卡戎好感上限", "卡戎送满", "卡戎最后一颗心"]),
    ("4 三头犬追逐战",    ["三头犬追逐战删了吗", "InfestedCerberus"]),
    ("5 纱线数值",        ["阿里阿德涅的纱线", "纱线", "纱线提升多少稀有度", "纱线的具体数值"]),
    ("6 马头是谁",        ["马头", "马头是谁"]),
    ("7 爱神特攻数值",    ["爱神特攻", "心碎乱舞", "爱神特攻倍率"]),
    ("8 强弓手射几箭",    ["强弓手射几箭", "ShadeBowUnit", "强弓手"]),
    ("9 墨利诺厄年龄",    ["墨利诺厄年龄", "墨利诺厄几岁"]),
]

for label, qs in GROUPS:
    print("=" * 78)
    print(label)
    print("=" * 78)
    for q in qs:
        r = R.lookup(q)
        rid = (r or {}).get("id")
        title = (r or {}).get("title") or ""
        ans = (r or {}).get("answer") or ""
        state = "命中" if r else "未命中"
        print("  [%s] %-22s -> %-30s %s" % (state, q, str(rid), title[:38]))
        if r:
            print("          答案长度 %d | 首行: %s" % (len(ans), ans.split("\n")[0][:70]))
    print()

print("=" * 78)
print("附：data/ 下相关数据文件是否已合入 recipe_lib")
print("=" * 78)
lib = R.load()["hades1"]
for key in ["yarn_final", "rarity_multiplier", "multiplier_algo"]:
    hit = [k for k, v in lib.items() if key in (v.get("title") or "") or key in k]
    print("  %-20s 相关条目: %s" % (key, hit[:4] if hit else "（无）"))

print()
print("含「纱线」「毛线」的条目：")
for k, v in lib.items():
    blob = (v.get("title") or "") + (v.get("answer") or "")
    if "纱线" in blob or "毛线" in blob:
        print("  - %-28s %s" % (k, (v.get("title") or "")[:50]))
