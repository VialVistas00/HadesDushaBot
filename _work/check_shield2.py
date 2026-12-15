import io
import sys
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

LIB = r"D:\hades-kb\index\recipe_lib.json"
lib = json.loads(open(LIB, encoding="utf-8").read())
h1 = lib["hades1"]

print("=== 盾相关条目现状 ===")
for rid, r in h1.items():
    t = r.get("title") or ""
    al = r.get("aliases") or []
    if "盾" in t or any("盾" in str(a) for a in al):
        print("-" * 50)
        print("id:", rid)
        print("  title:", t)
        print("  kind:", r.get("kind"))
        print("  aliases:", al[:10])

print()
print("=== 查 aspect_ 开头的条目有多少 ===")
n = [k for k in h1 if k.startswith("aspect_")]
print("  ", len(n), n[:10])
