# -*- coding: utf-8 -*-
"""给 scan_gaps.py 加「已处理台账」，避免同一件事每小时重复报。

问题：scan_activity() 每次扫 qq-activity.log 全部 4000 行，历史上被质疑过的
      消息（如 19:35「盾3盾2弄混了」）永远不会消失，于是每轮巡检都报同一条。
修法：_work/gaps_handled.json 记录已处理项的稳定 key；扫描后过滤，
      但报告里仍单列「已处理（本轮跳过）」让统计不失真。
"""
import sys, io, os, re, shutil, datetime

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


# ---- 1) 顶部加台账路径与读写函数 ----
rep('''OUT_DIR = os.path.join(KB, "_work")
os.makedirs(OUT_DIR, exist_ok=True)''',
    '''OUT_DIR = os.path.join(KB, "_work")
os.makedirs(OUT_DIR, exist_ok=True)
HANDLED_PATH = os.path.join(OUT_DIR, "gaps_handled.json")


# ── 已处理台账 ──────────────────────────────────────────────────────────
def load_handled():
    """读出已处理的 key 集合。文件不存在就是空集。"""
    try:
        with open(HANDLED_PATH, encoding="utf-8") as f:
            data = json.load(f)
        return {it.get("key"): it for it in data.get("handled", []) if it.get("key")}
    except Exception:
        return {}


def make_key(kind, payload):
    """稳定 key：同类 + 时间 + 内容摘要，同一个问题永远同一个 key。"""
    t = ""
    body = str(payload)
    m = re.search(r"\\[(\\d{2}:\\d{2}:\\d{2})\\]", body)
    if m:
        t = m.group(1)
    if kind == "user_challenge":
        m2 = re.search(r"未读[：:]\\s*(.+)$", body)
        if m2:
            body = m2.group(1)
    elif kind == "answer_giveup":
        m3 = re.search(r"(\\d{2}:\\d{2}:\\d{2})", body)
        if m3:
            t = m3.group(1)
    body = re.sub(r"\\s+", " ", body).strip()[:80]
    return "%s|%s|%s" % (kind, t, body)


def split_handled(hits, kind, handled):
    """把命中拆成（未处理, 已处理）。"""
    fresh, done = [], []
    for h in hits:
        payload = h if isinstance(h, str) else json.dumps(h, ensure_ascii=False)
        if kind == "user_challenge":
            payload = h
        k = make_key(kind, payload)
        if k in handled:
            done.append(h)
        else:
            fresh.append(h)
    return fresh, done''',
    "1) 台账读写 + key 生成")

# ---- 2) main 里做过滤 ----
rep('''    stamp = datetime.now().isoformat(timespec="seconds")
    giveup = scan_bridge_log()
    challenge = scan_activity()
    recipe_miss = scan_tool_calls()
    lib_gaps = scan_library_gaps()

    todo = []''',
    '''    stamp = datetime.now().isoformat(timespec="seconds")
    handled = load_handled()

    giveup_all = scan_bridge_log()
    challenge_all = scan_activity()
    recipe_miss_all = scan_tool_calls()
    lib_gaps_all = scan_library_gaps()

    giveup, giveup_done = split_handled(giveup_all, "answer_giveup", handled)
    challenge, challenge_done = split_handled(challenge_all, "user_challenge", handled)
    recipe_miss, recipe_done = split_handled(recipe_miss_all, "recipe_miss", handled)
    lib_gaps, lib_done = split_handled(lib_gaps_all, "library_gap", handled)
    done_total = len(giveup_done) + len(challenge_done) + len(recipe_done) + len(lib_done)

    todo = []''',
    "2) main 过滤已处理")

# ---- 3) 汇总表加一行 ----
rep('''    report.append("| 库内数值条目无数字 | %d |" % len(lib_gaps))
    report.append("")''',
    '''    report.append("| 库内数值条目无数字 | %d |" % len(lib_gaps))
    report.append("")
    if done_total:
        report.append("> 另有 **%d 条已处理并记账**（见 `_work/gaps_handled.json`），本轮不再重复报。"
                      % done_total)
        report.append("")''',
    "3) 汇总表加已处理说明")

# ---- 4) 无缺口时说明 ----
rep('''    if not todo:
        report.append("## 结果\\n\\n本轮没有发现缺口。\\n")''',
    '''    if not todo:
        if done_total:
            report.append("## 结果\\n\\n本轮没有发现**新**缺口；历史上的 %d 条已处理项已记账跳过。\\n"
                          % done_total)
        else:
            report.append("## 结果\\n\\n本轮没有发现缺口。\\n")''',
    "4) 无缺口文案")

# ---- 5) print 汇总带上已处理 ----
rep('''    print("缺口合计 %d 条（推脱%d / 质疑%d / 未命中%d / 库缺%d）" % (
        len(todo), len(giveup), len(challenge), len(recipe_miss), len(lib_gaps)))''',
    '''    print("新增缺口 %d 条（推脱%d / 质疑%d / 未命中%d / 库缺%d）；已处理跳过 %d 条" % (
        len(todo), len(giveup), len(challenge), len(recipe_miss), len(lib_gaps), done_total))''',
    "5) 控制台汇总")

print("=" * 70)
allok = True
for label, st in report:
    print("  [%s] %s" % (st, label))
    if not st.startswith("OK"):
        allok = False
print("=" * 70)

if not allok:
    print("[!] 有替换失败，未写入")
    sys.exit(1)

try:
    compile(src, P, "exec")
    print("[OK] 语法检查通过")
except SyntaxError as e:
    print("[FAIL] 语法错误:", e)
    sys.exit(1)

bak = P + ".bak-handled-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("备份:", os.path.basename(bak))
print("[OK] 写回 | 字节", len(orig), "->", len(src))
