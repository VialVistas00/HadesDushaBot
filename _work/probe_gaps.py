import json
import urllib.request
import urllib.parse
import base64

BASE = "http://127.0.0.1:8137"
TOK = "vmdev"

QUESTIONS = [
    ("hades存档文件在哪里", None),
    ("hades2 怎么才能见到老爹", None),
    ("存档迁移到steam", None),
    ("xbox版哈迪斯存档在哪", None),
    ("贝奥武夫形态怎么解锁", None),
    ("虚空宝扇是什么", None),
    ("灰飞烟灭是什么效果", None),
    ("黑魂是什么", None),
    ("盾4 是什么", None),
]


def call(path, params=None, timeout=60):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOK})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


lines = []
for q, g in QUESTIONS:
    params = {"q": q}
    if g:
        params["game"] = g
    try:
        d = call("/search", params)
        hit = d.get("hit")
        n_text = len(d.get("text") or [])
        n_code = len(d.get("code") or [])
        gloss = d.get("matched_glossary") or []
        lines.append(f"[{'OK ' if hit else 'MISS'}] {q}")
        lines.append(f"       hit={hit} text={n_text} code={n_code} 术语={gloss}")
        if hit and n_text:
            for t in (d.get("text") or [])[:2]:
                lines.append(f"       · {t.get('id')} | {(t.get('text') or '')[:50]}")
    except Exception as e:
        lines.append(f"[ERR ] {q} -> {e}")
    lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
