import json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
tok = open(r"C:\qq-bridge\state\console-token", encoding="utf-8").read().strip()
for name, url in (("bridge 3100", "http://127.0.0.1:3100/api/status?token="+tok),
                  ("kb 8137", "http://127.0.0.1:8137/health")):
    try:
        with urllib.request.urlopen(url, timeout=6) as r:
            d = json.loads(r.read().decode("utf-8","replace"))
        if "mode" in d:
            print(f"  {name}: dshReady={d.get('dshReady')} mode={d.get('mode')} onebot={(d.get('onebot') or {}).get('connected')}")
        else:
            print(f"  {name}: {d}")
    except Exception as e:
        print(f"  {name}: {type(e).__name__} {e}")
try:
    with urllib.request.urlopen("http://127.0.0.1:3100/api/presets?token="+tok, timeout=6) as r:
        p = json.loads(r.read().decode("utf-8","replace"))
    print("  presets:", [x.get("id") for x in (p.get("presets") or [])])
except Exception as e:
    print("  presets EXC", e)
