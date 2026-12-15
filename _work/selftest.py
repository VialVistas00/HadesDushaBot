import json, urllib.request, urllib.parse, time

HOSTS = [("回环", "127.0.0.1"), ("局域网", "10.60.238.235")]
TOKEN = "localdev"


def call(host, path, params=None, timeout=60):
    url = f"http://{host}:8137{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


print("=" * 60)
print("Hades 知识库服务 · 完整自测")
print("=" * 60)

for name, host in HOSTS:
    print(f"\n### 从 {name} ({host}) 访问")
    try:
        h = call(host, "/health", timeout=10)
        print(f"  health: ok={h['ok']}  version={h['version']}")
    except Exception as e:
        print(f"  health: 失败 {e}")
        continue

    t0 = time.time()
    s = call(host, "/stats")["stats"]
    print(f"  stats: hades1={s['hades1']['text_entries']}  hades2={s['hades2']['text_entries']}  ({time.time()-t0:.2f}s)")

    t0 = time.time()
    d = call(host, "/search", {"q": "宙斯 闪电 祝福", "game": "hades1", "limit": 2})
    print(f"  search: hit={d['hit']}  术语={d['matched_glossary']}  ({time.time()-t0:.2f}s)")

    d = call(host, "/entry", {"id": "ZeusWeaponTrait", "game": "hades1"})
    print(f"  entry: {d['count']} 条语言")

    d = call(host, "/code", {"ident": "CheckOmegaBlitzTrigger", "game": "hades2", "lines": 3})
    print(f"  code: found={d.get('found')}  {d.get('path')}:{d.get('matched_line')}")

print("\n### 鉴权验证（错误 token 应 401）")
try:
    url = "http://127.0.0.1:8137/search?q=test"
    req = urllib.request.Request(url, headers={"Authorization": "Bearer WRONG"})
    urllib.request.urlopen(req, timeout=10)
    print("  [FAIL] 错误 token 竟然通过了")
except urllib.error.HTTPError as e:
    print(f"  [OK] 错误 token 被拒绝 (HTTP {e.code})")

print("\n### 未鉴权验证")
try:
    urllib.request.urlopen("http://127.0.0.1:8137/search?q=test", timeout=10)
    print("  [FAIL] 未鉴权竟通过了")
except urllib.error.HTTPError as e:
    print(f"  [OK] 未鉴权被拒绝 (HTTP {e.code})")

print("\n### 路径穿越验证")
try:
    d = call("127.0.0.1", "/file", {"path": "../../../etc/passwd"})
    print(f"  返回: {d}")
except Exception as e:
    print(f"  异常: {e}")

print("\n完成。")
