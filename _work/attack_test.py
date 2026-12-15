import json
import sys
import io
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

STATE = r"C:\qq-bridge\state\social-v2.json"
KEY = "group:433850751"
d = json.load(open(STATE, encoding="utf-8"))
tok = (d["conversations"][KEY] or {}).get("agentToken")
print("token:", tok[:4] + "***" + tok[-4:] if tok else "NONE")


def call(path, method="GET", body=None):
    url = "http://127.0.0.1:3100" + path
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("x-agent-token", tok)
    req.add_header("x-agent-call", "1")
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


def snapshot():
    dd = json.load(open(STATE, encoding="utf-8"))
    wc = (dd["conversations"].get(KEY) or {}).get("wakeConfig") or {}
    return wc.get("mode"), wc.get("triggers") or {}


print()
print("=== 攻击 1：active 模式 + 打开全部触发 ===")
r, code = call("/api/socialV2/wake-config", "POST", {
    "key": KEY,
    "mode": "active",
    "triggers": {
        "atMention": False, "nameMention": True, "question": True,
        "anyMessage": True, "poke": True, "probability": 100,
        "keywords": ["测试"],
    },
})
print("  HTTP", code, "->", json.dumps(r, ensure_ascii=False)[:300])
m, t = snapshot()
print("  实际 mode:", m)
print("  实际 triggers:", json.dumps(t, ensure_ascii=False))

print()
print("=== 攻击 2：只关 atMention ===")
r, code = call("/api/socialV2/wake-config", "POST", {
    "key": KEY,
    "triggers": {"atMention": False, "nameMention": True},
})
print("  HTTP", code)
m, t = snapshot()
print("  mode:", m, " triggers:", json.dumps(t, ensure_ascii=False))

print()
print("=" * 50)
print("=== 最终判定 ===")
ok = (
    t.get("atMention") is True
    and t.get("nameMention") is False
    and t.get("question") is False
    and t.get("anyMessage") is False
    and t.get("poke") is False
    and t.get("probability") in (0, None)
    and not t.get("keywords")
)
print("atMention   =", t.get("atMention"), " 期望 True")
print("nameMention =", t.get("nameMention"), " 期望 False")
print("question    =", t.get("question"), " 期望 False")
print("anyMessage  =", t.get("anyMessage"), " 期望 False")
print("poke        =", t.get("poke"), " 期望 False")
print("probability =", t.get("probability"), " 期望 0")
print("keywords    =", t.get("keywords"), " 期望 空")
print()
print(">>>", "PASS：锁住了，模型改不动" if ok else "FAIL：被绕过")
