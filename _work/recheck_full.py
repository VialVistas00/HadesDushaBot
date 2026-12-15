# -*- coding: utf-8 -*-
"""全量重查历史对话：不依赖词表，把 bot 所有回复和用户所有消息拉出来交叉分析。
数据源（含轮转备份）：
  state/tool-calls.jsonl.1 + tool-calls.jsonl
  state/qq-activity.log.1 + qq-activity.log
"""
import sys, io, os, json, re
from collections import Counter, defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ST = r"C:\qq-bridge\state"
FILES_TC = [os.path.join(ST, "tool-calls.jsonl.1"), os.path.join(ST, "tool-calls.jsonl")]
FILES_AC = [os.path.join(ST, "qq-activity.log.1"), os.path.join(ST, "qq-activity.log")]

def read_all(files):
    out = []
    for p in files:
        if not os.path.isfile(p):
            continue
        try:
            out.extend(open(p, encoding="utf-8", errors="ignore").read().split("\n"))
        except Exception:
            pass
    return out

# ---------- 1. bot 的所有发出消息 ----------
bot_msgs = []
for line in read_all(FILES_TC):
    line = line.strip()
    if not line:
        continue
    try:
        j = json.loads(line)
    except Exception:
        continue
    if j.get("type") != "call":
        continue
    tool = str(j.get("tool") or "")
    if "send" not in tool:
        continue
    if not any(x in tool for x in ("send_message", "send_group_message")):
        continue
    try:
        a = json.loads(j.get("args") or "{}")
    except Exception:
        a = {}
    msg = a.get("messages") or a.get("message") or ""
    bot_msgs.append({
        "t": (j.get("time") or "")[5:19].replace("T", " "),
        "tool": tool.split("__")[-1],
        "msg": msg,
        "len": len(msg),
    })

print("=" * 82)
print("一、概况")
print("=" * 82)
print("  bot 发出消息（去重前）:", len(bot_msgs))
uniq = {}
for m in bot_msgs:
    uniq.setdefault(m["msg"].strip(), m)
print("  去重后:", len(uniq))
print("  空消息:", sum(1 for m in bot_msgs if not m["msg"].strip()))
print("  时间范围:", bot_msgs[0]["t"] if bot_msgs else "-", "→", bot_msgs[-1]["t"] if bot_msgs else "-")

# ---------- 2. 用户消息 ----------
users = []
for line in read_all(FILES_AC):
    line = line.strip()
    if not line or "消息已入未读" not in line:
        continue
    m = re.match(r"\[(\d\d:\d\d:\d\d)\]\s+(\S+).*?未读[：:]\s*(.*)$", line)
    if not m:
        continue
    users.append({"t": m.group(1), "raw": line, "text": m.group(3)})
print()
print("  用户消息:", len(users))

# ---------- 3. 宽口径推脱扫描（比词表宽） ----------
GIVEUP_WIDE = [
    "查不到", "没查到", "查不出", "取不到", "取不", "拿不到", "给不出", "给不了",
    "资料库里没", "资料库缺", "资料库没有", "库里没", "库里没有",
    "原文没写", "原文里没写", "没有收录", "无法确认", "不确定", "不清楚",
    "没有具体数字", "没有统一数字", "没有找到", "说不准", "对不上号",
    "不瞎编", "不编", "不敢说", "没法给", "答不了", "不知道",
    "大概", "可能吧", "或许是", "推测",
]
print()
print("=" * 82)
print("二、宽口径推脱命中（含「不知道 / 答不了 / 不瞎编」等）")
print("=" * 82)
hits = []
for m in bot_msgs:
    if not m["msg"].strip():
        continue
    ws = [w for w in GIVEUP_WIDE if w in m["msg"]]
    if ws:
        hits.append((m, ws))
seen = set()
for m, ws in hits:
    k = m["msg"][:60]
    if k in seen:
        continue
    seen.add(k)
    print("  [%s] %s" % (m["t"], "、".join(dict.fromkeys(ws))))
    print("     %s" % m["msg"].replace("\n", " ")[:240])
print("  —— 去重后 %d 条" % len(seen))

# ---------- 4. 用户质疑（宽口径） ----------
CH_WIDE = ["不对", "错了", "说反", "写反", "搞反", "弄混", "搞错",
           "你是不是", "还是有", "还是没有", "没有啊", "不是吧",
           "真的吗", "确定吗", "重新", "再查", "再确认", "??", "？？"]
print()
print("=" * 82)
print("三、用户消息里疑似质疑/追问（宽口径）")
print("=" * 82)
for u in users:
    ws = [w for w in CH_WIDE if w in u["text"]]
    if ws:
        print("  [%s] %s   <- %s" % (u["t"], u["text"][:110], "、".join(dict.fromkeys(ws))))
