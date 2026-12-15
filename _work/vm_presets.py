import json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
tok = open(r"C:\qq-bridge\state\console-token", encoding="utf-8").read().strip()
url = "http://127.0.0.1:3100/api/presets?token=" + tok
with urllib.request.urlopen(url, timeout=8) as r:
    d = json.loads(r.read().decode("utf-8", "replace"))
ps = d.get("presets") or []
print("preset 总数:", len(ps))
for p in ps:
    print("  -", p.get("id"), "| trust=", p.get("trust"), "| name=", p.get("name"), "| desc=", (p.get("description") or "")[:50])
print()
print("含 hades-qa:", any(p.get("id") == "hades-qa" for p in ps))
