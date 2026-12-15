#!/usr/bin/env bash
# 步骤 24：验证 OneBot + 配置动作档案
set -uo pipefail
DATA=/home/qqbot/NeroNet/data

echo "=== 1. 读取 OneBot 配置 ==="
cat "$DATA/config/onebot_3040423776.json" 2>/dev/null || ls -l "$DATA/config/"

echo
echo "=== 2. 提取 token ==="
TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' "$DATA/config/onebot_3040423776.json" 2>/dev/null | head -1 | sed 's/.*: *"//;s/"//')
echo "token 长度: ${#TOKEN}"

echo
echo "=== 3. 测试 get_login_info ==="
curl -s --max-time 10 -X POST http://127.0.0.1:3000/get_login_info \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}'

echo
echo
echo "=== 4. 当前动作配置 ==="
cat "$DATA/config/neronet-actions.json" 2>/dev/null || echo "(无)"

echo
echo "=== 5. 开放 qqbridge 动作档案 ==="
cat > "$DATA/config/neronet-actions.json" <<'JSON'
{"profiles":["qqbridge"],"extraActions":["get_group_list","get_friend_list","get_stranger_info","get_group_member_info","get_group_member_list"]}
JSON
chown qqbot:qqbot "$DATA/config/neronet-actions.json"
cat "$DATA/config/neronet-actions.json"

echo
echo "=== 6. 监听端口 ==="
ss -lntp 2>/dev/null | grep -E ":3000|:3001|:5099|:5100"
