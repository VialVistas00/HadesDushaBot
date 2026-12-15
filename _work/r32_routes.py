import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
S = r"C:\qq-bridge\src"
pats = re.compile(r"""(?:app|server|router)\.(get|post|put|delete)\(\s*['"]([^'"]+)['"]""")
found = []
for fn in sorted(os.listdir(S)):
    if not fn.endswith((".js", ".mjs")): continue
    p = os.path.join(S, fn)
    t = open(p, encoding="utf-8", errors="replace").read()
    for m in pats.finditer(t):
        found.append((fn, m.group(1).upper(), m.group(2)))
for f, meth, path in found:
    if "/api" in path:
        print(f"  {meth:6s} {path:34s} {f}")
