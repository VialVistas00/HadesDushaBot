import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
rows = []
with open(r"C:\qq-bridge\state\tool-calls.jsonl", encoding="utf-8", errors="ignore") as f:
    for line in f:
        try: rows.append(json.loads(line))
        except Exception: pass
sends = [d for d in rows if "send_message" in (d.get("tool") or "")]
d = sends[-1]
raw = d.get("args") or ""
print("RAW len:", len(raw))
print(raw[:1600])
