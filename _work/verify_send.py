import json
import base64
import time
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 433850751
BOT = "3040423776"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 headers={"Authorization": "Bearer " + TOK,
                                          "Content-Type": "application/json"},
                                 method="POST")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


lines = []

# 1) 发一条明确提问
res = post("/send_group_msg", {
    "group_id": GROUP,
    "message": [
        {"type": "at", "data": {"qq": BOT}},
        {"type": "text", "data": {"text": " 关羽形态怎么解锁？请查资料库"}},
    ],
})
mid = res.get("data", {}).get("message_id")
lines.append(f"发送 message_id={mid} status={res.get('status')}")

# 2) 立刻回读确认入群
time.sleep(4)
d = get(f"/get_group_msg_history?group_id={GROUP}&count=6")
msgs = d.get("data", {}).get("messages", [])
lines.append("--- 发送后 6 条 ---")
for m in msgs:
    parts = []
    for s in (m.get("message") or []):
        t = s.get("type")
        if t == "text":
            parts.append(s["data"].get("text", ""))
        elif t == "at":
            parts.append("@[" + str(s["data"].get("qq")) + "]")
    txt = "".join(parts).strip()
    if txt:
        who = "BOT" if str(m.get("user_id")) == BOT else str(m.get("user_id"))
        lines.append(f"[{who}] mid={m.get('message_id')} {txt[:120]}")

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
