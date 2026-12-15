#!/usr/bin/env bash
# 查看 social-v2.json 的真实结构
set -uo pipefail
echo "=== 顶层结构 ==="
python3 - <<'PY'
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
print('keys:', list(d.keys()))
for k, v in d.items():
    if isinstance(v, dict):
        print(f'  {k}: dict, keys={list(v.keys())[:8]}')
    elif isinstance(v, list):
        print(f'  {k}: list[{len(v)}]')
    else:
        print(f'  {k}: {type(v).__name__} = {str(v)[:80]}')
PY

echo
echo "=== 完整内容（截断 3000 字）==="
head -c 3000 /root/qq-bridge/state/social-v2.json
