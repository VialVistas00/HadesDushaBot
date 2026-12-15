import io, sys, json, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
rows = []
with open(r"C:\qq-bridge\state\tool-calls.jsonl", encoding="utf-8", errors="ignore") as f:
    for line in f:
        try: rows.append(json.loads(line))
        except Exception: pass
sends = [d for d in rows if "send_message" in (d.get("tool") or "")]
d = sends[-1]
print("时间:", d.get("time"))
a = json.loads(d.get("args") or "{}")
print("key:", a.get("key"))
print("=" * 60)
print(a.get("message") or a.get("messages"))
