# -*- coding: utf-8 -*-
"""修 scan_gaps.py 两个检测缺陷：

1) A 类（回答推脱）100% 漏检
   原 scan_bridge_log() 只扫 bridge.out 里含「AI 内部输出」的行 —— 那是 bot 的
   内心独白（当前文件里仅 1 行）。真正发给用户的回复走 qq_send_message 工具，
   记在 state/tool-calls.jsonl（50 条里 13 条含推脱词，一条都没抓到）。
   → 改成扫 tool-calls.jsonl 的 qq_send_message，同时保留 bridge.out 作为补充。

2) C 类（用户质疑）误报
   CHALLENGE 里的裸「你是不是」把「你是不是欠我几瓶酒」这种玩笑话判成质疑。
   → 删掉裸的「你是不是」，改成带宾语的版本；再加负向词兜底。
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


# ---- 1) CHALLENGE 收窄 + 负向词 ----
rep('''CHALLENGE = [
    "还是没有", "还是有", "没有啊", "不对", "错了", "弄混", "搞错",
    "你是不是", "又翻", "翻了", "还是没", "没找到具体", "给不出准确",
]''',
    '''CHALLENGE = [
    "还是没有", "还是有", "没有啊", "不对", "错了", "弄混", "搞错",
    # 「你是不是」太宽（会命中「你是不是欠我几瓶酒」这类玩笑）：
    # 只保留带宾语的质疑用法
    "你是不是搞错", "你是不是弄错", "你是不是又", "你是不是瞎",
    "又翻", "翻了", "还是没", "没找到具体", "给不出准确",
]
# 命中 CHALLENGE 但其实是闲聊/玩笑的负向词，直接排除
CHALLENGE_NEG = [
    "欠我", "欠你", "几瓶酒", "瓶酒", "哈哈", "嘿嘿", "嘻嘻", "开玩笑",
    "逗你", "夸你", "喜欢你", "嫁给我", "睡你", "吃了吗",
]''',
    "1) CHALLENGE 收窄 + 负向词表")

# ---- 2) scan_activity 应用负向词 ----
rep('''    lines = read_lines(path, limit=4000)
    for l in lines:
        if "消息已入未读" in l and any(w in l for w in CHALLENGE):
            hits.append(l.strip()[:300])
    return hits''',
    '''    lines = read_lines(path, limit=4000)
    for l in lines:
        if "消息已入未读" not in l:
            continue
        if not any(w in l for w in CHALLENGE):
            continue
        if any(w in l for w in CHALLENGE_NEG):
            continue
        hits.append(l.strip()[:300])
    return hits''',
    "2) scan_activity 排除玩笑话")

# ---- 3) 新增 tool-calls 版推脱扫描 ----
rep('''def scan_activity():''',
    '''def scan_sent_messages():
    """从 tool-calls.jsonl 抓真正发给用户的回复（含推脱词）。

    这是 A 类的主检测通道 —— bot 的回复走 qq_send_message，
    以前的 scan_bridge_log 只看内心独白，等于什么都没扫到。
    """
    hits = []
    path = os.path.join(BRIDGE, "state", "tool-calls.jsonl")
    if not os.path.isfile(path):
        return hits
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    j = json.loads(line)
                except Exception:
                    continue
                if j.get("type") != "call":
                    continue
                if "qq_send_message" not in str(j.get("tool") or ""):
                    continue
                try:
                    args = json.loads(j.get("args") or "{}")
                except Exception:
                    continue
                msg = args.get("messages") or ""
                if not msg:
                    continue
                ws = [w for w in GIVEUP if w in msg]
                if ws:
                    t = (j.get("time") or "")[11:19]
                    hits.append({
                        "src": "tool-calls.jsonl",
                        "time": t,
                        "words": ws,
                        "line": "[%s] %s" % (t, msg.replace("\\n", " ")[:600]),
                    })
    except Exception:
        pass
    return hits


def scan_activity():''',
    "3) 新增 tool-calls 版推脱扫描")

# ---- 4) main 里合并两路推脱 ----
rep('''    giveup_all = scan_bridge_log()''',
    '''    giveup_all = scan_bridge_log() + scan_sent_messages()''',
    "4) main 合并两路推脱")

# ---- 5) 报告里带上推脱词，便于分类 ----
rep('''    if giveup:
        report.append("## 一、回答推脱（重点）\\n")
        for h in giveup[:15]:
            report.append("```")
            report.append(h["line"])
            report.append("```\\n")''',
    '''    if giveup:
        report.append("## 一、回答推脱（重点）\\n")
        for h in giveup[:25]:
            ws = h.get("words") if isinstance(h, dict) else None
            if ws:
                report.append("- 推脱词：%s" % "、".join(ws))
            report.append("```")
            report.append(h["line"] if isinstance(h, dict) else str(h))
            report.append("```\\n")''',
    "5) 报告带推脱词")

print("=" * 72)
allok = True
for label, st in report:
    print("  [%s] %s" % (st, label))
    if not st.startswith("OK"):
        allok = False
print("=" * 72)

if not allok:
    print("[!] 有替换失败，未写入")
    sys.exit(1)

try:
    compile(src, P, "exec")
    print("[OK] 语法检查通过")
except SyntaxError as e:
    print("[FAIL] 语法错误:", e)
    sys.exit(1)

bak = P + ".bak-detector-" + TS
shutil.copy2(P, bak)
open(P, "w", encoding="utf-8").write(src)
print("备份:", os.path.basename(bak))
print("[OK] 写回 | 字节", len(orig), "->", len(src))
