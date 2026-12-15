import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
log = open(r"C:\qq-bridge\state\bridge.log", encoding="utf-8", errors="ignore").read().split("\n")
print("=== 10:06 之后所有含「唤醒 / 潜水 / 睡眠 / wake」的行 ===")
n = 0
for l in log:
    if not l.strip(): continue
    if re.search(r"10:(0[6-9]|[1-5]\d)|11:[0-4]\d", l) and ("唤醒" in l or "潜水" in l or "睡眠" in l or "wake" in l.lower()):
        print("  ", l.strip()[:200]); n += 1
print("  共", n, "行")

print()
print("=== 10:06 之后所有「工具统一发送」/「agent 处理出错」===")
for l in log:
    if re.search(r"10:(0[6-9]|[1-5]\d)|11:[0-4]\d", l) and ("发送" in l or "出错" in l or "静默" in l):
        print("  ", l.strip()[:200])
