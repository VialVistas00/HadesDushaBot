import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

P = r"C:\qq-bridge\state\social-v2.json"
d = json.load(open(P, encoding="utf-8"))

print("=== 顶层键 ===")
print(list(d.keys()))

for k, v in d.items():
    if isinstance(v, dict):
        print()
        print("=== %s (dict, %d keys) ===" % (k, len(v)))
        for kk in list(v.keys())[:6]:
            vv = v[kk]
            if isinstance(vv, dict):
                sub = list(vv.keys())[:12]
                print("  %s -> { %s }" % (kk, ", ".join(sub)))
                # 看 triggers
                if "triggers" in vv:
                    print("       triggers:", json.dumps(vv["triggers"], ensure_ascii=False))
                if "agentToken" in vv:
                    t = str(vv["agentToken"])
                    print("       agentToken:", t[:4] + "***" + t[-4:], "len=", len(t))
            else:
                print("  %s -> %s" % (kk, str(vv)[:80]))
