import os
import base64
import sys
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

lines = []
q = "畅通无阻"
items = rl.all_recipes()

lines.append("=== 所有 title/alias 含「畅通无阻」的条目 ===")
for r in items:
    t = r.get("title") or ""
    al = r.get("aliases") or []
    if "畅通无阻" in t or any("畅通无阻" in (a or "") for a in al):
        lines.append(f"  id={r.get('id')}")
        lines.append(f"    title={t}")
        lines.append(f"    kind={r.get('kind')}")
        lines.append(f"    aliases={al}")
        lines.append(f"    有answer={'是' if r.get('answer') else '否'}")
        lines.append("")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
