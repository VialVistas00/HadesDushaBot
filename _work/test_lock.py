import json
import urllib.request
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CFG = r"C:\qq-bridge\config.json"
cfg = json.load(open(CFG, encoding="utf-8"))
tok = cfg.get("authToken") or ""


def call(path, method="GET", body=None):
    url = "http://127.0.0.1:3100" + path
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("x-agent-token", tok)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return {"__error__": str(e)}


print("=== 测试：强行打开 nameMention/question/anyMessage + active ===")
body = {
    "key": "group:433850751",
    "mode": "active",
    "triggers": {
        "atMention": False,
        "nameMention": True,
        "question": True,
        "anyMessage": True,
    },
}
r = call("/api/socialV2/wake-config", "POST", body)
print(json.dumps(r, ensure_ascii=False, indent=2)[:1500])

print()
print("=== 读回状态 ===")
s = call("/api/socialV2/state?key=group:433850751")
st = s.get("state") or s
if isinstance(st, dict):
    print("mode   =", st.get("mode"))
    print("triggers:", json.dumps(st.get("triggers"), ensure_ascii=False))
else:
    print(json.dumps(s, ensure_ascii=False)[:800])
