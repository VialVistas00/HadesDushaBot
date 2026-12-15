import json
import base64
import urllib.request

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"
BOT = "3040423776"
GROUPS = [433850751, 958971920]

lines = []

for g in GROUPS:
    try:
        req = urllib.request.Request(
            f"{BASE}/get_group_member_info?group_id={g}&user_id={BOT}",
            headers={"Authorization": "Bearer " + TOK})
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read().decode()).get("data") or {}
        ts = d.get("shut_up_timestamp", 0)
        if ts:
            import time
            until = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))
            lines.append(f"group {g}: 禁言至 {until}")
        else:
            lines.append(f"group {g}: 未禁言")
    except Exception as e:
        lines.append(f"group {g}: 查询失败 {e}")

raw = "\n".join(lines).encode("utf-8")
print("B64:" + base64.b64encode(raw).decode("ascii"))
