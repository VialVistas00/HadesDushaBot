import json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"D:\数据文件\项目\Hades杜莎bot\_work\vm-logs\tool-calls.jsonl"
n = 0
for l in open(P, encoding="utf-8", errors="replace"):
    try: d = json.loads(l)
    except Exception: continue
    if d.get("type") != "call": continue
    if "send_message" not in (d.get("tool") or ""): continue
    print("RAW args:", (d.get("args") or "")[:400])
    try:
        a = json.loads(d.get("args") or "{}")
        print("KEYS:", list(a.keys()))
        print("VALS:", {k: str(v)[:120] for k, v in a.items()})
    except Exception as e:
        print("parse err", e)
    print("-" * 60)
    n += 1
    if n >= 3: break
