import json
import sys
import io
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

STATE = r"C:\qq-bridge\state\social-v2.json"
CTOK = r"C:\qq-bridge\state\console-token"
KEY = "group:433850751"

d = json.load(open(STATE, encoding="utf-8"))
atok = (d["conversations"][KEY] or {}).get("agentToken")
ctok = open(CTOK, encoding="utf-8").read().strip()

print("agentToken:", atok[:4] + "***" + atok[-4:])
print("consoleToken:", ctok[:4] + "***" + ctok[-4:])


def call(path, method="GET", body=None):
    url = "http://127.0.0.1:3100" + path
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("x-agent-token", atok)
    req.add_header("x-console-token", ctok)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8")), r.status
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8")), e.code
        except Exception:
            return {"__http__": e.code}, e.code
    except Exception as e:
        return {"__error__": str(e)}, 0


def snap():
    dd = json.load(open(STATE, encoding="utf-8"))
    wc = (dd["conversations"].get(KEY) or {}).get("wakeConfig") or {}
    return wc.get("mode"), wc.get("triggers") or {}


m0, t0 = snap()
print()
print("=== 初始状态 ===")
print("  mode:", m0)
print("  triggers:", json.dumps(t0, ensure_ascii=False))

print()
print("=== 攻击 1：active + 全开 ===")
r, code = call("/api/socialV2/wake-config", "POST", {
    "key": KEY,
    "mode": "active",
    "triggers": {
        "atMention": False, "nameMention": True, "question": True,
        "anyMessage": True, "poke": True, "probability": 100,
        "keywords": ["测试"],
    },
})
print("  HTTP", code)
print("  resp:", json.dumps(r, ensure_ascii=False)[:400])
m1, t1 = snap()
print("  >>> mode:", m1, " triggers:", json.dumps(t1, ensure_ascii=False))

print()
print("=== 攻击 2：只关 atMention 开 nameMention ===")
r2, code2 = call("/api/socialV2/wake-config", "POST", {
    "key": KEY,
    "triggers": {"atMention": False, "nameMention": True, "question": True},
})
print("  HTTP", code2)
m2, t2 = snap()
print("  >>> mode:", m2, " triggers:", json.dumps(t2, ensure_ascii=False))

print()
print("=" * 52)
ok = (
    t2.get("atMention") is True
    and t2.get("nameMention") is False
    and t2.get("question") is False
    and t2.get("anyMessage") is False
    and t2.get("poke") is False
    and t2.get("probability") in (0, None)
    and not t2.get("keywords")
)
for k, want in [("atMention", True), ("nameMention", False), ("question", False),
                ("anyMessage", False), ("poke", False), ("probability", 0), ("keywords", [])]:
    got = t2.get(k)
    mark = "OK " if got == want else "FAIL"
    print("  [%s] %-12s = %-8s (期望 %s)" % (mark, k, got, want))

# active 模式是否也被接受
print()
print("  active 模式被接受:", m1 == "active", "(mode 允许 active，但触发条件仍锁死)")

print()
print(">>>", "PASS" if ok else "FAIL")
