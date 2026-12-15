# -*- coding: utf-8 -*-
"""每小时巡检：找出「答不上来 / 答错 / 人格没挂上」的问题，输出可执行的修复清单。

判定来源（由强到弱）：
  A. 机器人**实际发出**的消息里含推脱词（账册里没记 / 查不到 / 没对上号 …）
  B. 用户追问词（不对 / 错了 / 弄混 / 你确定 …）
  C. 配方未命中：调过 hades_recipe，随后又退回 hades_search（说明没查到）
  D. 应当带数值的条目里一个数字都没有
  E. 人格信号缺失：回复用「资料库查询员」口吻而不是杜莎口吻（preset 没挂上会这样）

关键修正（2026-11-27）：
  · 旧版扫 logs/bridge.out 里的「AI 内部输出」——那是思考过程，不是发出去的话；
    真正发到群里的是 state/tool-calls.jsonl 中 qq_send_message 的 messages 字段。
  · 旧版 GIVEUP 词表是给「资料库查询员」写的，换成杜莎之后全失效。
  · 旧版 kind=="数值数据" 这个类别在 recipe_lib 里根本不存在，D 类一直是死代码。
  · 新增按时间增量扫描（_work/.last_scan），避免每小时重复报同一批老问题。

用法（在 VM 上跑）：
  python scan_gaps.py            # 增量：只看上次巡检之后
  python scan_gaps.py --full     # 全量：重扫所有历史
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta

KB = os.environ.get("HADES_KB_DIR", r"D:\hades-kb")
BRIDGE = r"C:\qq-bridge"
OUT_DIR = os.path.join(KB, "_work")
STATE = os.path.join(OUT_DIR, ".last_scan")
os.makedirs(OUT_DIR, exist_ok=True)

TOOL_CALLS = os.path.join(BRIDGE, "state", "tool-calls.jsonl")
ACTIVITY = os.path.join(BRIDGE, "state", "qq-activity.log")
BRIDGE_LOG = os.path.join(BRIDGE, "state", "bridge.log")

# ── A. 推脱词 ────────────────────────────────────────────────────────────
# 杜莎口吻：谈工作用「账册 / 翻 / 记 / 找着」，谈不确定用「说不准 / 拿不准」
GIVEUP = [
    # 旧口吻（保留，防回退）
    "原文里没写", "原文没写", "资料库里没", "资料库缺", "没有收录",
    "给不出", "取不到", "没有具体数字", "没有统一数字", "资料库没有",
    # 通用
    "查不到", "没查到", "没有找到", "找不到",
    # 杜莎口吻
    "账册上没", "账册里没", "账册没", "账上没", "没记这个", "没写着",
    "没找着", "没对上号", "对不上号", "没翻到", "翻不到",
    "说不准", "拿不准", "不敢打包票", "不敢瞎说", "不敢乱说",
    "这个我真不知道", "我真不知道", "我不清楚", "我不太清楚",
    "得问问承包商", "我得再去翻",
]
# 强烈信号：明确表示给不出答案
HARD_GIVEUP = ["查不到", "没查到", "没有找到", "找不到", "账册上没", "账册里没",
               "没记这个", "没找着", "没对上号", "对不上号", "真不知道", "给不出", "取不到"]

# ── B. 质疑词 ────────────────────────────────────────────────────────────
CHALLENGE = [
    "还是没有", "还是有", "没有啊", "不对", "错了", "弄混", "搞错",
    "你是不是", "又翻", "翻了", "还是没", "没找到具体", "给不出准确",
    "你确定", "确定吗", "真的假的", "不是吧", "错了吧", "搞反", "反了",
    "胡说", "瞎说", "瞎编", "编的吧",
]

# ── E. 人格信号 ──────────────────────────────────────────────────────────
# 杜莎标志：敬语 / 结巴 / 干活动作
DUSA_MARKERS = ["殿下", "呃…", "呃……", "噢…", "哎呀", "那个…", "我翻", "账册",
                "我这就", "包在我", "唔…", "我查着了", "翻到了", "我再翻", "说不准"]
# 旧「资料库查询员」口吻：出现这些说明人格没挂上
CODEY_MARKERS = ["根据资料库", "我检索到", "资料库显示", "按代码看", "从代码来看",
                 "这个查过原文", "材料显示", "本资料库"]

# ── D. 应当含数值的 kind ─────────────────────────────────────────────────
NUMERIC_KINDS = {"武器/形态商店", "虚空之镜升级", "资源", "赏金", "世界升级"}


def read_last_scan():
    try:
        with open(STATE, encoding="utf-8") as f:
            return datetime.fromisoformat(f.read().strip())
    except Exception:
        return datetime.now() - timedelta(hours=6)


def write_last_scan():
    with open(STATE, "w", encoding="utf-8") as f:
        f.write(datetime.now().isoformat(timespec="seconds"))


def parse_time(s):
    if not s:
        return None
    s = str(s).replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is not None:
            dt = dt.astimezone().replace(tzinfo=None)
        return dt
    except Exception:
        return None


# ── A：扫机器人实际发出的文本 ────────────────────────────────────────────
def scan_sent(since):
    """从 qq_send_message 的 messages 字段取真实发出的内容。"""
    hits = []
    if not os.path.isfile(TOOL_CALLS):
        return hits
    with open(TOOL_CALLS, encoding="utf-8", errors="ignore") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") != "call":
                continue
            tool = d.get("tool") or ""
            if "send_message" not in tool and "qq_reply" not in tool:
                continue
            ts = parse_time(d.get("time"))
            if ts and ts < since:
                continue
            try:
                args = json.loads(d.get("args") or "{}")
            except Exception:
                continue
            msg = args.get("messages") or args.get("message") or ""
            if not isinstance(msg, str) or len(msg) < 4:
                continue
            hit_words = [w for w in GIVEUP if w in msg]
            if not hit_words:
                continue
            hits.append({
                "time": d.get("time"),
                "key": args.get("key"),
                "words": hit_words,
                "hard": any(w in HARD_GIVEUP for w in hit_words),
                "text": msg[:500],
            })
    hits.sort(key=lambda h: (not h["hard"], h.get("time") or ""))
    return hits


# ── B：扫用户质疑 ────────────────────────────────────────────────────────
def scan_activity(since):
    """qq-activity.log 只有 [HH:MM:SS]，没有日期。用「今天此刻」回推，
    回推后早于 now 就再减一天，以此跨零点。"""
    hits = []
    if not os.path.isfile(ACTIVITY):
        return hits
    now = datetime.now()
    with open(ACTIVITY, encoding="utf-8", errors="ignore") as f:
        lines = f.read().split("\n")[-5000:]
    for l in lines:
        if "消息已入未读" not in l:
            continue
        if not any(w in l for w in CHALLENGE):
            continue
        m = re.match(r"\[(\d{2}):(\d{2}):(\d{2})\]", l.strip())
        if m:
            h, mi, se = (int(x) for x in m.groups())
            try:
                t = now.replace(hour=h, minute=mi, second=se, microsecond=0)
            except ValueError:
                continue
            if t > now:
                t -= timedelta(days=1)
            if t < since:
                continue
        hits.append(l.strip()[:300])
    return hits


# ── C：配方未命中（recipe 之后退回 search）────────────────────────────────
def scan_recipe_miss(since):
    """同一次会话里，hades_recipe 之后 90 秒内又调了 hades_search → 多半是没查到。"""
    if not os.path.isfile(TOOL_CALLS):
        return []
    events = []
    with open(TOOL_CALLS, encoding="utf-8", errors="ignore") as f:
        for line in f:
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") != "call":
                continue
            tool = d.get("tool") or ""
            if "hades_recipe" not in tool and "hades_search" not in tool:
                continue
            ts = parse_time(d.get("time"))
            if ts and ts < since:
                continue
            events.append((ts, d.get("key"), tool, d.get("args")))
    events = [e for e in events if e[0]]
    events.sort(key=lambda e: e[0])

    hits = []
    for i, (ts, key, tool, args) in enumerate(events):
        if "hades_recipe" not in tool:
            continue
        for ts2, key2, tool2, args2 in events[i + 1:i + 4]:
            if key2 != key:
                continue
            if (ts2 - ts).total_seconds() > 90:
                break
            if "hades_search" in tool2:
                hits.append({
                    "time": ts.isoformat(timespec="seconds"),
                    "key": key,
                    "recipe_args": str(args)[:140],
                    "search_args": str(args2)[:140],
                })
                break
    return hits


# ── D：库内条目缺数值 ────────────────────────────────────────────────────
def scan_library_gaps():
    lib_path = os.path.join(KB, "index", "recipe_lib.json")
    try:
        lib = json.loads(open(lib_path, encoding="utf-8").read())
    except Exception:
        return []
    gaps = []
    for g, items in lib.items():
        for rid, r in items.items():
            if r.get("kind") not in NUMERIC_KINDS:
                continue
            body = " ".join([
                r.get("description") or "",
                " ".join(r.get("flat") or []),
                " ".join((s.get("text") or "") for s in (r.get("steps") or [])),
            ])
            if not body.strip():
                gaps.append({"game": g, "id": rid, "title": r.get("title"), "why": "内容全空"})
            elif not re.search(r"\d", body):
                gaps.append({"game": g, "id": rid, "title": r.get("title"), "why": "通篇无数字"})
    return gaps


# ── E：人格信号 ──────────────────────────────────────────────────────────
def scan_persona(since):
    """最近发出的消息里，如果大量是「资料库查询员」口吻、且没有杜莎标志 → 人格没挂上。
    增量窗口太短（<3 条）时回退到最近 12 小时采样，否则永远采不到样。"""
    if not os.path.isfile(TOOL_CALLS):
        return None
    now = datetime.now()

    def collect(start):
        out = []
        with open(TOOL_CALLS, encoding="utf-8", errors="ignore") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                if d.get("type") != "call" or "send_message" not in (d.get("tool") or ""):
                    continue
                ts = parse_time(d.get("time"))
                if ts and ts < start:
                    continue
                try:
                    args = json.loads(d.get("args") or "{}")
                except Exception:
                    continue
                m = args.get("messages") or ""
                if isinstance(m, str) and len(m) > 10:
                    out.append(m)
        return out

    msgs = collect(since)
    scope = "增量窗口"
    if len(msgs) < 3:
        msgs = collect(now - timedelta(hours=12))
        scope = "最近12小时"

    msgs = msgs[-10:]          # 只看最近 10 条：人格刚切换时，历史旧发言不该一直拉低比例
    if len(msgs) < 3:
        return None
    dusa = sum(1 for m in msgs if any(k in m for k in DUSA_MARKERS))
    codey = sum(1 for m in msgs if any(k in m for k in CODEY_MARKERS))
    return {"total": len(msgs), "dusa": dusa, "codey": codey, "scope": scope,
            "ratio_dusa": round(dusa / len(msgs), 2)}


def main():
    full = "--full" in sys.argv
    since = read_last_scan() if not full else datetime.now() - timedelta(days=30)
    stamp = datetime.now().isoformat(timespec="seconds")

    sent = scan_sent(since)
    challenge = scan_activity(since)
    recipe_miss = scan_recipe_miss(since)
    lib_gaps = scan_library_gaps()
    persona = scan_persona(since)

    # 重复推脱：同一个条目/函数在同一批里被推脱 ≥2 次 —— 用户反复问、机器人反复答不上来，
    # 这是最该立刻补的缺口（例：阿里阿德涅纱线提升多少，被推了三次）
    # 聚类方式：每条消息只取一个「主锚点」（最长的那串标识符），避免同一条消息
    # 因为含多个 Id 而在报告里出现三次。
    topic_re = re.compile(r"\b([A-Z][A-Za-z0-9_]{5,})\b")
    topics = {}
    for h in sent:
        ids = topic_re.findall(h["text"])
        if not ids:
            continue
        main = max(set(ids), key=lambda x: (ids.count(x), len(x)))
        topics.setdefault(main, []).append(h)
    repeats = [{"topic": t, "count": len(v), "times": [x.get("time") for x in v],
                "sample": v[0]["text"][:300], "all_texts": [x["text"][:120] for x in v]}
               for t, v in topics.items() if len(v) >= 2]
    repeats.sort(key=lambda x: -x["count"])

    todo = []
    for r in repeats:
        todo.append({"type": "repeat_giveup", "detail": r})
    for h in sent:
        if not h["hard"] and any(r["topic"] in h["text"] for r in repeats):
            continue          # 重复推脱已单独列出，不再重复计数
        todo.append({"type": "answer_giveup", "hard": h["hard"], "detail": h})
    for c in challenge:
        todo.append({"type": "user_challenge", "detail": c})
    for r in recipe_miss:
        todo.append({"type": "recipe_miss", "detail": r})
    for g in lib_gaps[:10]:   # 只带前 10 条：这类需要人工判断，全量灌进去只会淹掉真缺口
        todo.append({"type": "library_gap", "detail": g})
    if persona and persona["ratio_dusa"] < 0.5 and persona["codey"] > 0:
        todo.append({"type": "persona_missing", "detail": persona})

    hard_n = sum(1 for h in sent if h["hard"])

    R = []
    R.append("# Hades 知识库缺口巡检 · %s\n" % stamp)
    R.append("扫描窗口：%s 之后（%s）\n" % (since.isoformat(timespec="seconds"),
                                       "全量" if full else "增量"))
    R.append("## 汇总\n")
    R.append("| 类型 | 数量 |")
    R.append("|---|---|")
    R.append("| **重复推脱（同一主题 ≥2 次）** | **%d** |" % len(repeats))
    R.append("| 回答推脱（其中硬推脱 %d） | %d |" % (hard_n, len(sent)))
    R.append("| 用户质疑 | %d |" % len(challenge))
    R.append("| 配方未命中后改查 search | %d |" % len(recipe_miss))
    R.append("| 库内条目缺数值 | %d |" % len(lib_gaps))
    R.append("| 人格信号 | %s |" % (
        "未采样" if not persona else
        "正常（%d/%d 条带杜莎语气）" % (persona["dusa"], persona["total"]) if persona["ratio_dusa"] >= 0.5 else
        "**异常**（%d/%d 条，旧口吻 %d 条）" % (persona["dusa"], persona["total"], persona["codey"])))
    R.append("")

    if repeats:
        R.append("## 〇、重复推脱（最高优先级：用户反复问，我们反复答不上来）\n")
        for r in repeats[:8]:
            R.append("### `%s`  ×%d" % (r["topic"], r["count"]))
            R.append("出现时间：%s" % "、".join(x or "?" for x in r["times"]))
            R.append("```")
            R.append(r["sample"])
            R.append("```")
            R.append("→ 处理：进源码把这件事查到底（`hades_source` 的 block/extract/trace），"
                     "查实后写成 `data/*.json` 条目，别再让下一轮重复推脱。\n")

    if sent:
        R.append("## 一、机器人答不上来（按严重度排）\n")
        for h in sent[:12]:
            R.append("### %s  `%s`  %s" % (h.get("time", ""), h.get("key", ""),
                                          "（硬）" if h["hard"] else ""))
            R.append("命中词：%s" % "、".join(h["words"]))
            R.append("```")
            R.append(h["text"])
            R.append("```\n")

    if challenge:
        R.append("## 二、用户质疑（优先级最高）\n")
        for c in challenge[:15]:
            R.append("- %s" % c)
        R.append("")

    if recipe_miss:
        R.append("## 三、配方未命中\n")
        for r in recipe_miss[:10]:
            R.append("- %s `%s`" % (r["time"], r["key"]))
            R.append("  - recipe: %s" % r["recipe_args"])
            R.append("  - 随后 search: %s" % r["search_args"])
        R.append("")

    if lib_gaps:
        R.append("## 四、库内条目缺数值\n")
        for g in lib_gaps[:25]:
            R.append("- %s / %s 「%s」：%s" % (g["game"], g["id"], g["title"], g["why"]))
        R.append("")

    if persona and persona["ratio_dusa"] < 0.5 and persona["codey"] > 0:
        R.append("## 五、人格可能没挂上\n")
        R.append("最近 %d 条发言里只有 %d 条带杜莎语气，%d 条像「资料库查询员」。"
                 % (persona["total"], persona["dusa"], persona["codey"]))
        R.append("检查：`/api/presets` 是否含 hades-qa；`state/bridge.log` 是否有「已挂载 preset hades-qa」。")
        R.append("注意 DSH 必须用 HPCT 身份启动（WMI），用 SYSTEM 会让 DSH_HOME 指错、preset 消失。\n")

    if not todo:
        R.append("## 结果\n\n本轮没有发现缺口。\n")

    rp = os.path.join(OUT_DIR, "gaps_report.md")
    with open(rp, "w", encoding="utf-8") as f:
        f.write("\n".join(R))

    tp = os.path.join(OUT_DIR, "gaps_todo.json")
    with open(tp, "w", encoding="utf-8") as f:
        json.dump({"time": stamp, "since": since.isoformat(timespec="seconds"),
                   "count": len(todo), "items": todo}, f, ensure_ascii=False, indent=2)

    write_last_scan()
    print("[OK] %s" % rp)
    print("[OK] %s" % tp)
    print("缺口合计 %d（推脱%d/质疑%d/未命中%d/库缺%d）%s" % (
        len(todo), len(sent), len(challenge), len(recipe_miss), len(lib_gaps),
        "" if not persona else " 人格 %d/%d" % (persona["dusa"], persona["total"])))


if __name__ == "__main__":
    main()
