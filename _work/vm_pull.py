import json, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"; GROUP = 433850751
def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE+path, data=data, headers={"Authorization":"Bearer "+TOK,"Content-Type":"application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))
h = post("/get_group_msg_history", {"group_id": GROUP, "count": 6})
for m in ((h.get("data") or {}).get("messages") or []):
    s = (m.get("sender") or {}); name = s.get("card") or s.get("nickname") or str(m.get("user_id"))
    parts=[]
    for seg in (m.get("message") or []):
        if seg.get("type")=="text": parts.append(seg["data"].get("text",""))
        elif seg.get("type")=="at": parts.append("@"+str(seg["data"].get("qq")))
    t = time.strftime("%H:%M:%S", time.localtime(m.get("time",0)))
    print("[%s] %s: %s" % (t, name, "".join(parts).strip()[:600]))
