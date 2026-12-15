import sys
import base64
import io

sys.path.insert(0, r"D:\hades-kb\tools")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import recipe_lookup as rl

lines = []
items = rl.all_recipes()

lines.append("=== 社区常识类条目 ===")
for r in items:
    if r.get("kind") == "社区常识":
        lines.append(f"  id={r.get('id')}  title={r.get('title')}")
        lines.append(f"     aliases={r.get('aliases')}")

lines.append("")
lines.append("=== 找 faq_xbox_save ===")
for r in items:
    if "xbox" in (r.get("id") or "").lower():
        lines.append(f"  {r}")

print("B64:" + base64.b64encode("\n".join(lines).encode("utf-8")).decode("ascii"))
