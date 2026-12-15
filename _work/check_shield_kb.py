import io
import sys
import json
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

LIB = r"D:\hades-kb\index\recipe_lib.json"
lib = json.loads(open(LIB, encoding="utf-8").read())
h1 = lib.get("hades1", {})

print("=== 所有盾相关的条目 ===")
for rid, r in sorted(h1.items()):
    t = (r.get("title") or "")
    al = " ".join(r.get("aliases") or [])
    if "盾" in t or "盾" in al or "Shield" in rid or "Shield" in al:
        print("-" * 55)
        print("id     :", rid)
        print("title  :", t)
        print("kind   :", r.get("kind"))
        print("weapon :", r.get("weapon"))
        print("aliases:", r.get("aliases"))
        ans = (r.get("answer") or "")
        if ans:
            print("answer[:120]:", ans[:120].replace("\n", " / "))
