import os, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.setdefault("HADES_KB_TOKEN", "vmdev")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
mine.TOKEN = "vmdev"

QS = [
    "\u54c8\u8fea\u65af2\u91cc \u63d0\u9ad8\u795d\u798f\u7a00\u6709\u5ea6\u7684\u5854\u7f57\u724c\u4f1a\u5f71\u54cd\u8d4b\u80fd\u795d\u798f\u7684\u51fa\u73b0\u6982\u7387\u5417",
    "\u7b2c\u56db\u5c42\u72d7\u7cae\u7684\u51fa\u73b0\u6709\u6ca1\u6709\u4ec0\u4e48\u89c4\u5f8b",
    "\u5361\u620e\u7684\u94b1\u888b\u600e\u4e48\u83b7\u5f97",
    "\u600e\u4e48\u5728\u8001\u7239\u6218\u4e2d\u4f7f\u7528\u58a8\u7eaa\u62c9\u4f34\u5076",
    "\u53cc\u91cd\u795d\u798f\u5728\u53cc\u795e\u623f\u4e3a\u4ec0\u4e48\u4e0d\u80fd\u51fa\u73b0",
    "\u600e\u4e48\u89e3\u9501\u4e8c\u4ee3\u7684\u9ed1\u591c\u8bd5\u70bc",
    "\u7f8e\u72c4\u4e9a\u6709\u54ea\u4e9b\u795d\u798f",
]
for q in QS:
    r = mine.mine(q, want_save=False)
    print("=" * 70)
    print("Q:", q)
    print("ok:", r["ok"], "| ms:", r["elapsed_ms"])
    for c in r["conclusion"][:3]:
        print("   ·", c[:160])
    for e in r["evidence"][:3]:
        print("   [%s] %s" % (e["id"], e["src"]))
        if e.get("text"):
            print("        ", e["text"][:90])
