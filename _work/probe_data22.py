# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import recipe_lookup as R

lib = R.load()["hades1"]

print("=" * 78)
print("一、val_rarity_multiplier（爱神特攻/纱线倍率条目）")
print("=" * 78)
e = lib.get("val_rarity_multiplier") or {}
print("title:", e.get("title"))
print("kind:", e.get("kind"))
print("aliases:", e.get("aliases"))
print("answer 长度:", len(e.get("answer") or ""))
print("--- answer 前 900 字 ---")
print((e.get("answer") or "")[:900])

print()
print("=" * 78)
print("二、answer 为空 / 极短的条目（用户会收到空答案）")
print("=" * 78)
empty = []
for k, v in lib.items():
    a = v.get("answer") or ""
    d = v.get("description") or ""
    if len(a) == 0 and len(d) == 0:
        empty.append(k)
print("answer 与 description 都空的条目数:", len(empty))
for k in empty[:25]:
    v = lib[k]
    print("  - %-30s kind=%-14s title=%s" % (k, str(v.get("kind")), (v.get("title") or "")[:40]))

print()
print("=" * 78)
print("三、PlayerUnit（墨利诺厄）条目详情")
print("=" * 78)
p = lib.get("PlayerUnit") or {}
for key in ("title", "kind", "answer", "description", "flat", "aliases"):
    v = p.get(key)
    if isinstance(v, list):
        print("  %-12s %s" % (key, v[:8]))
    else:
        print("  %-12s %s" % (key, str(v)[:160]))

print()
print("=" * 78)
print("四、含「强弓手 / ShadeBow」的条目")
print("=" * 78)
found = False
for k, v in lib.items():
    blob = (v.get("title") or "") + (v.get("answer") or "") + (v.get("description") or "")
    if "强弓手" in blob or "ShadeBow" in blob or "Strongbow" in blob:
        found = True
        print("  - %-30s %s" % (k, (v.get("title") or "")[:50]))
if not found:
    print("  （无）")

print()
print("=" * 78)
print("五、含「马头」的条目")
print("=" * 78)
found = False
for k, v in lib.items():
    blob = (v.get("title") or "") + (v.get("answer") or "") + (v.get("description") or "")
    if "马头" in blob:
        found = True
        print("  - %-30s %s" % (k, (v.get("title") or "")[:50]))
if not found:
    print("  （无）")
