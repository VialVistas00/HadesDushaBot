import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
src = open(r"C:\qq-bridge\src\bridge.js", encoding="utf-8", errors="replace").read()
lines = src.split("\n")
print("=== 「回复检查」相关 ===")
for i, l in enumerate(lines, 1):
    if "回复检查" in l or "replyCheck" in l or "replyCheckDelay" in l:
        print(f"  {i}: {l.strip()[:170]}")
print()
print("=== config 里可控的 socialV2 字段（含 check/reply）===")
for i, l in enumerate(lines, 1):
    if re.search(r"socialV2\??\.(wake|send)\.\w+", l) and ("??" in l or "||" in l):
        s = l.strip()
        if len(s) < 160:
            print(f"  {i}: {s[:160]}")
