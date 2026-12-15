import json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
tok = open(r"C:\qq-bridge\state\console-token", encoding="utf-8").read().strip()
for path in ("/api/status", "/api/presets", "/api/dsh", "/api/sessions"):
    url = "http://127.0.0.1:3100" + path + "?token=" + tok
    try:
        with urllib.request.urlopen(url, timeout=8) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
        print("=" * 60)
        print(path)
        print(json.dumps(d, ensure_ascii=False, indent=1)[:1500])
    except Exception as e:
        print(f"{path}: {type(e).__name__} {e}")
