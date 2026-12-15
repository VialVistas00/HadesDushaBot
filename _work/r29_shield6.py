import json, glob, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
for f in sorted(glob.glob(r"D:\hades-kb\data\*.json")):
    try:
        doc = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    for e in doc.get("entries", []):
        if not isinstance(e, dict):
            continue
        eid = str(e.get("id") or "")
        ttl = str(e.get("title") or "")
        if "shield" in eid.lower() or "盾" in ttl or "ShieldRush" in eid or "ShieldTwo" in eid:
            print(os.path.basename(f), "|", eid, "|", ttl[:60], "| kind=", e.get("kind"))
