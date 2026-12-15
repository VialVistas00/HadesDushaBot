# -*- coding: utf-8 -*-
"""清掉我误发到群里的测试消息（是 bot 账号发的，所以它不是提问，只是噪声）。"""
import json, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOK = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
BASE = "http://127.0.0.1:3000"


def post(path, payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"},
        method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


for mid in sys.argv[1:]:
    try:
        print(mid, '->', post("/delete_msg", {"message_id": int(mid)})[:200])
    except Exception as e:
        print(mid, 'EXC', e)
