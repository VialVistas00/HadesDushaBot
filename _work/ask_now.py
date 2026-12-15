import json
import base64
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
GROUP = 958971920
BOT = "3040423776"

lines = []

# 发送 @ 提问（禁言只影响机器人发言，不影响它接收）
payload = {
    "group_id": GROUP,
    "message": [
        {"type": "at", "data": {"qq": BOT}},
        {"type": "text", "data": {"text": " 关羽形态怎么解锁？"}},
    ],
}
data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
req = urllib.request.Request(BASE + "/send_group_msg", data=data,
                             headers={"Authorization": "Bearer " + TOK,
                                      "Content-Type": "application/json"},
                             method="POST")
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        lines.append("sending_result=" + r.read().decode()[:200])
except Exception as e:
    lines.append(f"sending_error={e}")

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
