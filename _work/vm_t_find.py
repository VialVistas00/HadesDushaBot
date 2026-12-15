import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import mine

for ident, g in [("MagnetismTrait","hades1"), ("AthenaBackstabDebuffTrait","hades1"),
                 ("BowBondTrait","hades1"), ("DusaAssistTrait","hades1")]:
    t = time.time()
    hits = mine.find_ident(ident, g)
    dt = (time.time()-t)*1000
    print("%-32s %-8s blocks=%d  %.0fms  %s" % (
        ident, g, len(hits), dt,
        ("%s:%d" % (hits[0][0], hits[0][1])) if hits else "未找到"))
    if hits:
        got = mine.grab_fields(hits[0][2], mine.NUMERIC_FIELDS)
        print("     字段:", {k: v[:20] for k, v in list(got.items())[:4]})

print()
print("--- name_hits 实际返回 ---")
for q in ("伴偶菲迪持续多久", "自动收回的加成是多少", "炫目之光的加成是多少", "罗摩形态效果有多强"):
    print(" %-18s -> %s" % (q, mine.name_hits(q, "hades1")[:4]))
