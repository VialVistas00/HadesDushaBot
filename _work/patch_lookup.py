# -*- coding: utf-8 -*-
"""修补 tools/recipe_lookup.py：
1) HINTS["涅墨西斯"] 指向废弃 TraitName SwordAmmoWaveTrait（源码里被注释掉）→ SwordCriticalParryTrait
2) 3.5 步的「退化到全库取第 N 个形态」是张冠李戴（盾4 会答成剑1）→ 改为按 title 精确匹配
3) 第 5 步「武器+序号」因 merge 写入 weapon=None 而永远失效（"矛的第四形态"查不到）
   → 同样用 title 精确兜底
"""
import sys, io, os, re, shutil, datetime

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
        return False
    src = src.replace(old, new)
    report.append((label, "OK"))
    return True


# ---- 1) 废弃 TraitName ----
rep('    "涅墨西斯": "SwordAmmoWaveTrait",',
    '    "涅墨西斯": "SwordCriticalParryTrait",   # 原 SwordAmmoWaveTrait 是源码里 -- 注释掉的废弃名',
    "1) 涅墨西斯 -> SwordCriticalParryTrait")

# ---- 2) 插入辅助函数（放在 ORDINAL 定义之后、lookup 之前）----
anchor = 'KIND_WORDS = ['
helper = '''# 一代六武器：官方全名 -> title 里的单字前缀
_SHORT = {
    "冥界之刃": "剑", "永恒之矛": "矛", "混沌之盾": "盾",
    "索心弓": "弓", "双子之拳": "拳", "狮鹫坚炮": "炮",
}
_TITLE_WN = re.compile(r'^\\s*([剑矛盾弓拳炮])\\s*([1-4一二三四])\\s*=')


def _by_title_weapon_num(items, wkey, num):
    """按条目 title 的「盾2 = ...」前缀精确对武器+序号。

    merge_faq.py 合并进来的条目 weapon 字段一律是 None，所以不能靠
    r["weapon"] 过滤；也不能「从全库形态条目里取第 N 个」（那会张冠李戴）。
    """
    if not num:
        return None
    short = _SHORT.get(wkey)
    if not short and wkey in ("剑", "矛", "盾", "弓", "拳", "炮"):
        short = wkey
    if not short:
        return None
    for r in items:
        m = _TITLE_WN.match(r.get("title") or "")
        if m and m.group(1) == short and ORDINAL.get(m.group(2)) == num:
            return r
    return None


'''
rep(anchor, helper + anchor, "2) 插入 _by_title_weapon_num")

# ---- 3) 3.5 步：去掉危险的「全库取第 N 个」----
rep('''            # 武器名可能没对上（hades2 的武器名不同），退化到全库找
            cands = [r for r in items if r.get("kind", "").endswith("形态")]
            if cands:
                idx = min(nkey - 1, len(cands) - 1)
                return cands[idx]''',
    '''            # weapon 字段缺失：按 title 的「盾N = ...」精确匹配武器+序号。
            # 绝不能再「从全库形态条目里取第 nkey-1 个」——那会张冠李戴
            # （全库第 1 条是 aspect_map_all，盾4 会答成剑1、弓2 会答成盾2）。
            hit = _by_title_weapon_num(items, wkey, nkey)
            if hit:
                return hit''',
    "3) 3.5 步 fallback 改为 title 匹配")

# ---- 4) 第 5 步：记录 wkey ----
rep('''    weapon = None
    for w, wcn in WEAPON_HINTS.items():
        if w in q:
            weapon = wcn
            break''',
    '''    weapon = None
    wkey = None
    for w, wcn in WEAPON_HINTS.items():
        if w in q:
            weapon = wcn
            wkey = w
            break''',
    "4) 第 5 步记录 wkey")

# ---- 5) 第 5 步：cands 为空时 title 兜底 ----
rep('''            idx = min(num - 1, len(cands) - 1)
            return cands[idx]
    if weapon and not num:''',
    '''            idx = min(num - 1, len(cands) - 1)
            return cands[idx]
        # weapon 字段一律是 None（merge_faq 写死），这里按 title 兜底
        hit = _by_title_weapon_num(items, wkey, num)
        if hit:
            return hit
    if weapon and not num:''',
    "5) 第 5 步 title 兜底")

print("=" * 70)
allok = True
for label, st in report:
    print("  [%s] %s" % (st, label))
    if not st.startswith("OK"):
        allok = False
print("=" * 70)

if not allok:
    print("[!] 有替换未成功，未写入")
    sys.exit(1)

# 语法检查
try:
    compile(src, P, "exec")
    print("[OK] 语法检查通过")
except SyntaxError as e:
    print("[FAIL] 语法错误:", e)
    sys.exit(1)

bak = P + ".bak-titlefallback-" + TS
shutil.copy2(P, bak)
print("备份:", os.path.basename(bak))
open(P, "w", encoding="utf-8").write(src)
print("[OK] 写回", P, "| 字节", len(orig), "->", len(src))
