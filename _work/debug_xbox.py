import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

lines = []
q = "xbox版哈迪斯存档在哪"

# 复现 lookup 的每一步
items = rl.all_recipes()
ql = q.lower()

lines.append(f"查询: {q}")

# 步骤2: 标题包含
lines.append("")
lines.append("=== 步骤2：标题包含命中 ===")
for r in items:
    t = (r.get("title") or "").lower()
    if t and t in ql:
        lines.append(f"  title={t!r}  id={r.get('id')}")

# 步骤3: 别名
lines.append("")
lines.append("=== 步骤3：别名命中 ===")
hits = []
for r in items:
    for a in (r.get("aliases") or []):
        if a and a.lower() in ql:
            hits.append((len(a), a, r.get("id"), r.get("title")))
hits.sort(reverse=True)
for h in hits[:8]:
    lines.append(f"  len={h[0]:2d}  alias={h[1]!r}  -> {h[2]}  {h[3]}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
