import json, urllib.request, urllib.parse

BASE = "http://127.0.0.1:8137"
TOK = "localdev"


def call(path, params=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


print("=== 1. /health ===")
print(" ", call("/health"))

print("\n=== 2. /stats ===")
s = call("/stats")["stats"]
print("  hades1:", s["hades1"])
print("  hades2:", s["hades2"])

print("\n=== 3. /search 中文检索 ===")
d = call("/search", {"q": "宙斯 闪电 祝福", "game": "hades1", "limit": 3})
print("  hit:", d["hit"], "| 术语:", d["matched_glossary"])
for t in d["text"][:3]:
    print("   -", t["id"], "|", t["text"][:60])

print("\n=== 4. /entry 精确 Id ===")
d = call("/entry", {"id": "ZeusWeaponTrait", "game": "hades1"})
print("  条数:", d["count"], "| 语言:", [r["lang"] for r in d["rows"]][:5])

print("\n=== 5. /code 代码定位 ===")
d = call("/code", {"ident": "CheckOmegaBlitzTrigger", "game": "hades2", "lines": 5})
print("  found:", d.get("found"), "| path:", d.get("path"), "| line:", d.get("matched_line"))
