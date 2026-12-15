import os, io, sys, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

print("=== DSH profiles ===")
for base in (r"C:\Users\HPCT\.dsh\profiles",):
    for d in sorted(os.listdir(base)):
        p = os.path.join(base, d)
        if os.path.isdir(p):
            print(" ", d, sorted(os.listdir(p))[:12])

print()
print("=== cordis.patch.yml 里的 provider / model 段 ===")
cands = glob.glob(r"C:\Users\HPCT\.dsh\profiles\*\cordis.patch.yml")
for c in cands:
    t = open(c, encoding="utf-8", errors="replace").read()
    print("---", c, len(t), "chars")
    for m in re.finditer(r"^.*(provider|model|apiKey|baseUrl|deepseek|trae|workbuddy).*$", t, re.M | re.I):
        line = m.group(0).strip()
        if len(line) > 160:
            line = line[:160] + "…"
        print("   ", line)

print()
print("=== qq-agent-presets 目录 ===")
for base in (r"C:\Users\HPCT\.dsh\profiles\node_modules\qq-agent-presets\presets",
             r"C:\qq-bridge\dsh\agent-presets"):
    if os.path.isdir(base):
        print(" ", base)
        for f in sorted(os.listdir(base)):
            fp = os.path.join(base, f)
            print("    ", f, ("<DIR>" if os.path.isdir(fp) else os.path.getsize(fp)))
