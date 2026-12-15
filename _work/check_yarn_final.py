import io
import sys
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

LIB = r"D:\hades-kb\index\recipe_lib.json"
lib = json.loads(open(LIB, encoding="utf-8").read())
h1 = lib["hades1"]

print("=== 纱线相关条目 ===")
for rid, r in h1.items():
    t = r.get("title") or ""
    al = r.get("aliases") or []
    if "纱线" in t or any("纱线" in str(a) for a in al):
        print("-" * 50)
        print("id:", rid)
        print("  title:", t)
        print("  kind:", r.get("kind"))
        print("  answer[:150]:", (r.get("answer") or "")[:150].replace("\n", " / "))

print()
print("=== 检查 val_yarn_final / sys_rarity_upgrade / val_yarn_two_kinds 是否存在 ===")
for k in ("val_yarn_final", "sys_rarity_upgrade", "val_yarn_two_kinds"):
    print("  %s -> %s" % (k, "有" if k in h1 else "缺"))
