# -*- coding: utf-8 -*-
"""往群里发一条真实问题，然后拉最近的群消息，看杜莎怎么回。"""
import json, sys, time, urllib.request

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 433850751
BOT = "3040423776"

QUESTION = sys.argv[1] if len(sys.argv) > 1 else "双重祝福是什么"
WAIT = int(sys.argv[2]) if len(sys.argv) > 2 else 45


def post(path, payload, timeout=30):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"},
        method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


print(f'发送: @{BOT} {QUESTION}')
r = post("/send_group_msg", {
    "group_id": GROUP,
    "message": [
        {"type": "at", "data": {"qq": BOT}},
        {"type": "text", "data": {"text": " " + QUESTION}},
    ],
})
print('send ->', json.dumps(r, ensure_ascii=False)[:200])

print(f'\n等待 {WAIT}s …')
time.sleep(WAIT)

print('\n=== 最近群消息 ===')
h = post("/get_group_msg_history", {"group_id": GROUP, "count": 8})
msgs = (h.get("data") or {}).get("messages") or []
for m in msgs:
    sender = (m.get("sender") or {})
    name = sender.get("card") or sender.get("nickname") or str(m.get("user_id"))
    parts = []
    for seg in (m.get("message") or []):
        if seg.get("type") == "text":
            parts.append(seg["data"].get("text", ""))
        elif seg.get("type") == "at":
            parts.append("@" + str(seg["data"].get("qq")))
    body = "".join(parts).strip()
    t = time.strftime("%H:%M:%S", time.localtime(m.get("time", 0)))
    print(f'[{t}] {name}: {body[:400]}')
