import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

P = r"C:\qq-bridge\state\social-v2.json"
d = json.load(open(P, encoding="utf-8"))
convs = d.get("conversations") or {}

for key in ("group:433850751", "group:958971920", "private:2733450423"):
    c = convs.get(key)
    if not c:
        print(key, "-> 不存在")
        continue
    print("=" * 55)
    print(key)
    wc = c.get("wakeConfig") or {}
    print("  wakeConfig 键:", list(wc.keys()))
    print("  mode:", wc.get("mode"))
    print("  infinite:", wc.get("infinite"))
    print("  triggers:", json.dumps(wc.get("triggers"), ensure_ascii=False))
    print("  lastWakeReason:", str(c.get("lastWakeReason"))[:80])
    print("  unread:", len(c.get("unread") or []))

print()
print("=" * 55)
print("paused:", d.get("paused"))
