#!/usr/bin/env bash
set -euo pipefail
P=/opt/hades-kb/tools/hades_kb_mcp.py

echo "=== 修复前 ==="
grep -c 'list_all' "$P" || true

# 用 python 精确替换
python3 - "$P" <<'PY'
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
s = s.replace("from recipe_lookup import lookup, format_recipe, list_all",
              "from recipe_lookup import lookup, format_recipe, kind_summary")
# 把 items = list_all(...) 之后那段替换掉
old_tail = '''    items = list_all(game)
    if not items:
        return "配方库为空，请检查 /opt/hades-kb/index/recipe_lib.json。"
    lines = [f"没有找到「{q}」对应的武器形态解锁配方。",
             "", "当前配方库收录的形态："]
    for x in items:
        lines.append(f"  · {x['title']}（{x['weapon']} 第 {x['index']} 形态，{x['id']}）")
    lines.append("")
    lines.append("可以换成本名再问，比如「关羽形态怎么解锁」。")
    return "\\n".join(lines)'''
new_tail = '''    try:
        stats = kind_summary(game)
    except Exception:
        stats = {}
    lines = [f"没有找到「{q}」对应的解锁配方。", ""]
    if stats:
        lines.append("当前配方库按类别收录：")
        for k, v in stats.items():
            lines.append(f"  · {k}：{v} 条")
        lines.append("")
    lines.append("可以换成本名再问，比如「关羽形态怎么解锁」「矛的第四形态」。")
    return "\\n".join(lines)'''
if old_tail not in s:
    print("  [WARN] 尾部片段未精确匹配，改用逐行替换")
    out = []
    skip = False
    for line in s.splitlines():
        if 'items = list_all(game)' in line:
            skip = True
            out.append(new_tail)
            continue
        if skip:
            if line.strip().startswith('return "\\n".join(lines)'):
                skip = False
            continue
        out.append(line)
    s = "\n".join(out) + "\n"
else:
    s = s.replace(old_tail, new_tail)

open(p, 'w', encoding='utf-8').write(s)
print("  已写入")
PY

echo
echo "=== 修复后 ==="
echo -n "  list_all 残留: "; grep -c 'list_all' "$P" || true
echo -n "  kind_summary: "; grep -c 'kind_summary' "$P" || true

echo
echo "=== 立即验证 ==="
printf '%s\n' \
 '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
 '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"hades_recipe","arguments":{"query":"矛的第四形态"}}}' \
 | timeout 20 python3 "$P" > /tmp/v.txt 2>&1
python3 - <<'PY'
import json
for line in open('/tmp/v.txt', encoding='utf-8'):
    line = line.strip()
    if not line.startswith('{'):
        continue
    d = json.loads(line)
    if d.get('id') == 3:
        print(d['result']['content'][0]['text'][:500])
PY
