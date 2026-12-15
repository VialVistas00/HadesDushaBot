import sys, traceback, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine
q, game = "关羽形态怎么解锁", "hades1"
print("hints ok:", any(k in q for k in mine.UNLOCK_HINTS))
print("HERE =", mine.HERE)
try:
    sys.path.insert(0, mine.HERE)
    from recipe_lookup import lookup, format_recipe
    r = lookup(q, game=game if game in ("hades1","hades2") else None)
    print("r is truthy:", bool(r))
    if r:
        t = format_recipe(r)
        print("t type:", type(t), "len:", len(t) if hasattr(t,"__len__") else "?")
        srcs = r.get("sources")
        print("srcs:", srcs)
except Exception:
    traceback.print_exc()
