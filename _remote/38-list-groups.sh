#!/usr/bin/env bash
# 获取群列表，判断 owner 与 allow 配置
set -uo pipefail

TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')

echo "=== 群列表 ==="
curl -s --max-time 20 -X POST http://127.0.0.1:3000/get_group_list \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}' \
  | python3 -c "
import json,sys
d=json.load(sys.stdin)
for g in d.get('data',[]):
    print(f\"{g.get('group_id')}  {g.get('group_name')}\")
"

echo
echo "=== QQ 资料 ==="
curl -s --max-time 20 -X POST http://127.0.0.1:3000/get_stranger_info \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"user_id":3040423776}' | head -c 300
