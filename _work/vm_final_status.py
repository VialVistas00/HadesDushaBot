import json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
tok = open(r"C:\qq-bridge\state\console-token", encoding="utf-8").read().strip()
with urllib.request.urlopen("http://127.0.0.1:3100/api/status?token="+tok, timeout=8) as r:
    d = json.loads(r.read().decode("utf-8","replace"))
print("  DSH ready :", d.get("dshReady"))
print("  onebot    :", (d.get("onebot") or {}).get("connected"), "/ online", (d.get("onebot") or {}).get("accountOnline"))
print("  mode      :", d.get("mode"))
with urllib.request.urlopen("http://127.0.0.1:3100/api/presets?token="+tok, timeout=8) as r:
    p = json.loads(r.read().decode("utf-8","replace"))
print("  presets   :", [x.get("id") for x in (p.get("presets") or [])])
