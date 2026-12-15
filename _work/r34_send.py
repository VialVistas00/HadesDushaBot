import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\qq-bridge\state\tool-calls.jsonl"
rows = []
with open(p, encoding="utf-8", errors="ignore") as f:
    for line in f:
        try: rows.append(json.loads(line))
        except Exception: pass
print("总", len(rows))
sends = [d for d in rows if "send_message" in (d.get("tool") or "")]
print("send_message 条数", len(sends))
for d in sends[-2:]:
    print("=" * 60)
    print(d.get("time"), "|", d.get("tool"))
    print((d.get("args") or "")[:900])
