import sys, traceback
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
print("UNLOCK_HINTS 命中:", [k for k in mine.UNLOCK_HINTS if k in "关羽形态怎么解锁"])
try:
    sys.path.insert(0, mine.HERE)
    from recipe_lookup import lookup, format_recipe
    print("import OK")
    r = lookup("关羽形态怎么解锁", game="hades1")
    print("lookup ->", type(r), (list(r)[:6] if isinstance(r, dict) else r))
    if r:
        t = format_recipe(r)
        print("format 前 200:", t[:200].replace("\n"," "))
except Exception:
    traceback.print_exc()
print("--- 直接调 _try_recipe ---")
t, s = mine._try_recipe("关羽形态怎么解锁", "hades1")
print("text:", (t or "")[:150])
print("srcs:", s)
