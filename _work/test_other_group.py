import json
import base64
import time
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 958971920
BOT = "3040423776"


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data,
                                 headers={"Authorization": "Bearer " + TOK,
                                          "Content-Type": "application/json"},
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode("utf-8")
    except Exception as e:
        return f"EXC: {e}"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


lines = []

# 检查该群是否也禁言
info = get(f"/get_group_member_info?group_id={GROUP}&user_id={BOT}")
d = info.get("data") or {}
lines.append(f"禁言时间戳={d.get('shut_up_timestamp')}")

r = post("/send_group_msg", {
    "group_id": GROUP,
    "message": [
        {"type": "at", "data": {"qq": BOT}},
        {"type": "text", "data": {"text": " 关羽形态怎么解锁？"}},
    ],
})
lines.append("@提问结果: " + r[:200])

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
