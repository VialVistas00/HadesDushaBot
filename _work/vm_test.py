import json
import urllib.request
import urllib.parse
import time

BASE = "http://127.0.0.1:8137"
TOK = "vmdev"


def call(path, params=None, timeout=60):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOK})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8"))
    return data, time.time() - t0


print("=== VM 上的知识库服务自测 ===")

d, dt = call("/health")
print(f"[health] {dt:.2f}s ok={d['ok']}")

d, dt = call("/stats")
s = d["stats"]
print(f"[stats] {dt:.2f}s hades1={s['hades1']['text_entries']} hades2={s['hades2']['text_entries']}")

d, dt = call("/search", {"q": "宙斯 闪电 祝福", "game": "hades1", "limit": 2})
print(f"[search] {dt:.2f}s hit={d['hit']} 术语={d['matched_glossary']}")
for t in d["text"][:2]:
    print(f"   - {t['id']}")

d, dt = call("/entry", {"id": "ZeusWeaponTrait", "game": "hades1"})
print(f"[entry] {dt:.2f}s rows={d['count']}")

d, dt = call("/code", {"ident": "CheckOmegaBlitzTrigger", "game": "hades2", "lines": 3})
print(f"[code] {dt:.2f}s found={d.get('found')} {d.get('path')}:{d.get('matched_line')}")

d, dt = call("/answer", {"q": "银颅 特殊", "game": "hades2", "limit": 2})
print(f"[answer] {dt:.2f}s hit={d['hit']}")
print("   " + d["reply"][:120].replace("\n", " "))
