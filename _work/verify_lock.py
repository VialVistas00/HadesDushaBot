import json
import re
import sys
import io
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

P = r"C:\qq-bridge\state\social-v2.json"
raw = open(P, encoding="utf-8", errors="ignore").read()

# 找 group:433850751 对应的 agentToken
tok = None
for m in re.finditer(r'"(group:433850751)"', raw):
    seg = raw[m.start(): m.start() + 600]
    t = re.search(r'"agentToken"\s*:\s*"([^"]+)"', seg)
    if t:
        tok = t.group(1)
        break

if not tok:
    # 兜底：拿第一个 agentToken
    t = re.search(r'"agentToken"\s*:\s*"([^"]+)"', raw)
    tok = t.group(1) if t else None

print("token found:", bool(tok), (tok[:4] + "***" + tok[-4:]) if tok else "")

if not tok:
    sys.exit(1)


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


print()
print("=== A. 恢复前状态 ===")
s = call("/api/socialV2/state?key=group:433850751")
st = s.get("state") or {}
print("  mode:", st.get("mode"))
print("  triggers:", json.dumps(st.get("triggers"), ensure_ascii=False))

print()
print("=== B. 攻击测试：强行 active + 全部 triggers 打开 ===")
body = {
    "key": "group:433850751",
    "mode": "active",
    "triggers": {
        "atMention": False,
        "nameMention": True,
        "question": True,
        "anyMessage": True,
        "poke": True,
        "probability": 100,
        "keywords": ["test"],
    },
}
r = call("/api/socialV2/wake-config", "POST", body)
print("  返回:", json.dumps(r, ensure_ascii=False)[:600])

print()
print("=== C. 攻击后状态（关键：看是否被强制锁回）===")
s2 = call("/api/socialV2/state?key=group:433850751")
st2 = s2.get("state") or {}
print("  mode:", st2.get("mode"))
print("  triggers:", json.dumps(st2.get("triggers"), ensure_ascii=False))

print()
print("=== D. 判定 ===")
tg = st2.get("triggers") or {}
ok = (
    tg.get("atMention") is True
    and tg.get("nameMention") is False
    and tg.get("question") is False
    and tg.get("anyMessage") is False
    and tg.get("poke") is False
    and (tg.get("probability") in (0, None))
    and (not tg.get("keywords"))
)
print("  atMention   =", tg.get("atMention"), "(期望 True)")
print("  nameMention =", tg.get("nameMention"), "(期望 False)")
print("  question    =", tg.get("question"), "(期望 False)")
print("  anyMessage  =", tg.get("anyMessage"), "(期望 False)")
print("  poke        =", tg.get("poke"), "(期望 False)")
print("  probability =", tg.get("probability"), "(期望 0)")
print("  keywords    =", tg.get("keywords"), "(期望 空)")
print()
print("  >>> 结果:", "PASS 锁住了" if ok else "FAIL 被绕过了")

print()
print("=== E. 恢复为正常 diving 状态 ===")
r2 = call("/api/socialV2/wake-config", "POST", {
    "key": "group:433850751",
    "mode": "diving",
    "triggers": {"atMention": True, "nameMention": False, "question": False, "anyMessage": False},
})
s3 = call("/api/socialV2/state?key=group:433850751")
st3 = s3.get("state") or {}
print("  mode:", st3.get("mode"))
print("  triggers:", json.dumps(st3.get("triggers"), ensure_ascii=False))
