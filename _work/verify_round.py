# -*- coding: utf-8 -*-
"""本轮改动验证：
A) 盾2/盾3 多种问法实测（正式名/俗称/编号/解锁）
B) 24 条效果段脏数据复查（\Column / 英文残留 / 引文）
C) 全库形态映射矛盾重扫
"""
import sys, io, os, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import recipe_lookup as R

FAIL = []
def check(cond, msg):
    print(("  [OK] " if cond else "  [FAIL] ") + msg)
    if not cond:
        FAIL.append(msg)

print("=" * 78)
print("A) 盾2 / 盾3 问法实测")
print("=" * 78)
CASES = [
    ("盾2",           "卡俄斯"),
    ("盾二",           "卡俄斯"),
    ("混沌之盾第二形态", "卡俄斯"),
    ("混沌之盾第2形态",  "卡俄斯"),
    ("卡俄斯形态",      "卡俄斯"),
    ("盾2怎么解锁",     "卡俄斯"),
    ("第二个盾形态",     "卡俄斯"),
    ("盾的第二个形态",   "卡俄斯"),
    ("盾3",           "宙斯"),
    ("盾三",           "宙斯"),
    ("混沌之盾第三形态", "宙斯"),
    ("混沌之盾第3形态",  "宙斯"),
    ("宙斯形态",        "宙斯"),
    ("盾3怎么解锁",     "宙斯"),
    ("第三个盾形态",     "宙斯"),
    ("盾的第三个形态",   "宙斯"),
]
for q, expect in CASES:
    r = R.lookup(q)
    rid = (r or {}).get("id")
    title = (r or {}).get("title") or ""
    a = (r or {}).get("answer") or ""
    ok = bool(r) and (expect in title) and (expect in a)
    check(ok, "%-16s -> %-32s %s" % (q, str(rid), title[:34]))
    if r and q.endswith("怎么解锁"):
        check("【解锁方式" in a, "     %s 含【解锁方式】" % q)

print()
print("=" * 78)
print("B) 24 条效果段脏数据复查")
print("=" * 78)
lib = R.load()["hades1"]
bad = 0
PAT_EN = re.compile(r"[A-Za-z]{4,}")
for k, v in lib.items():
    if "形态" not in (v.get("kind") or ""):
        continue
    a = v.get("answer") or v.get("description") or ""
    m = re.search(r"【效果】([\s\S]*?)(?=\n【|$)", a)
    eff = m.group(1) if m else ""
    probs = []
    if "\\Column" in eff:
        probs.append("Column脏标记")
    if "ItalicFormat" in eff or "#Format" in eff:
        probs.append("格式标记")
    if "{$" in eff or "{!" in eff:
        probs.append("未解析占位符")
    # 允许的英文：专有招式英文名（括号内）不算
    en = [w for w in PAT_EN.findall(eff) if w not in
          ("GilgameshSpecial", "Tackle", "ZeusAspect", "Aspect", "Chaos", "Zeus",
           "Beowulf", "Arthur", "Achilles", "GuanYu", "Rama", "Talos",
           "Gilgamesh", "Lucifer", "Hades", "Tooltip")]
    if en:
        probs.append("英文残留:" + ",".join(sorted(set(en))[:4]))
    if probs:
        bad += 1
        print("  [FAIL] %-32s %s" % (k, probs))
        print("         %s" % eff.replace("\n", " / ")[:130])
check(bad == 0, "24 条效果段无脏数据（实际问题 %d 条）" % bad)

print()
print("=" * 78)
print("C) 全库形态映射矛盾重扫")
print("=" * 78)
TRUTH = {
    ("剑",1):"扎格列欧斯",("剑",2):"涅墨西斯",("剑",3):"波塞冬",("剑",4):"亚瑟",
    ("矛",1):"扎格列欧斯",("矛",2):"阿喀琉斯",("矛",3):"哈迪斯",("矛",4):"关羽",
    ("盾",1):"扎格列欧斯",("盾",2):"卡俄斯",("盾",3):"宙斯",("盾",4):"贝奥武夫",
    ("弓",1):"扎格列欧斯",("弓",2):"喀戎",("弓",3):"赫拉",("弓",4):"罗摩",
    ("拳",1):"扎格列欧斯",("拳",2):"塔罗斯",("拳",3):"得墨忒尔",("拳",4):"吉尔伽美什",
    ("炮",1):"扎格列欧斯",("炮",2):"厄里斯",("炮",3):"赫斯提亚",("炮",4):"路西法",
}
CN = {"一":1,"二":2,"三":3,"四":4,"1":1,"2":2,"3":3,"4":4}
WC = ["冥界之刃","永恒之矛","混沌之盾","索心弓","双子之拳","狮鹫坚炮"]
PA = re.compile(r"([剑矛盾弓拳炮])\s*([1-4一二三四])\s*[=＝是→:：]\s*([\u4e00-\u9fa5]{2,4})形态")
PB = re.compile(r"([\u4e00-\u9fa5]{2,4})形态\s*[=＝是→:：]\s*([剑矛盾弓拳炮])\s*([1-4一二三四])")
def okn(nm):
    return "第" not in nm and not any(w in nm for w in WC)
tot = 0
for game in ("hades1", "hades2"):
    for k, v in R.load().get(game, {}).items():
        blob = "\n".join([str(v.get("title","")), str(v.get("answer","") or v.get("description","")),
                          " ".join(v.get("aliases") or [])])
        for m in PA.finditer(blob):
            w, n, nm = m.group(1), CN.get(m.group(2)), m.group(3)
            if okn(nm) and (w,n) in TRUTH and TRUTH[(w,n)] != nm:
                tot += 1
                print("  [FAIL] %s %s -> 应为%s" % (k, m.group(0), TRUTH[(w,n)]))
        for m in PB.finditer(blob):
            nm, w, n = m.group(1), m.group(2), CN.get(m.group(3))
            if okn(nm) and (w,n) in TRUTH and TRUTH[(w,n)] != nm:
                tot += 1
                print("  [FAIL] %s %s -> 应为%s" % (k, m.group(0), TRUTH[(w,n)]))
check(tot == 0, "全库 %d 条无形态映射矛盾（实际 %d）" % (
    len(R.load().get("hades1",{})) + len(R.load().get("hades2",{})), tot))

print()
print("=" * 78)
print("结果:", "全部通过" if not FAIL else ("失败 %d 项" % len(FAIL)))
for f in FAIL:
    print("  -", f)
print("=" * 78)
sys.exit(0 if not FAIL else 1)
