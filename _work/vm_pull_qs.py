import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BR = r"C:\qq-bridge"
qs = []
for f in ("qq-activity.log", "qq-activity.log.1"):
    p = os.path.join(BR, "state", f)
    if not os.path.exists(p):
        continue
    for l in open(p, encoding="utf-8", errors="replace"):
        if "消息已入未读" not in l:
            continue
        body = l.split("消息已入未读：", 1)[-1].strip()
        # 去掉引用块和 @，只留问句
        body = re.sub(r"^\[引用[^\]]*\]", "", body)
        body = re.sub(r"@\S+\s*", "", body)
        body = body.strip()
        if 5 <= len(body) <= 60 and ("?" in body or "？" in body or any(
                k in body for k in ("怎么", "多少", "什么", "为什么", "能不能", "是不是", "哪"))):
            qs.append(body)
seen, out = set(), []
for q in qs:
    if q not in seen:
        seen.add(q)
        out.append(q)
print("去重后真实提问:", len(out))
json.dump(out, open(r"C:\Users\HPCT\real_qs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for q in out[:40]:
    print("  ", q)
