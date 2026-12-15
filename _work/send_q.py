import json
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 433850751
BOT = "3040423776"


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"},
        method="POST")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


msg = [
    {"type": "at", "data": {"qq": BOT}},
    {"type": "text", "data": {"text": " 关羽形态怎么解锁？"}},
]
res = post("/send_group_msg", {"group_id": GROUP, "message": msg})
print("发送结果:", json.dumps(res, ensure_ascii=False))
