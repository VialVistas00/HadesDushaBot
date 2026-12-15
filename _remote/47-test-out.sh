#!/usr/bin/env bash
# 步骤 47：通过 OneBot 给 owner 发测试消息，验证出站能力
set -uo pipefail

TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')
OWNER=2733450423

echo "=== 1. 向 owner 发一条纯文本（测试出站）==="
curl -s --max-time 30 -X POST http://127.0.0.1:3000/send_private_msg \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"user_id\":$OWNER,\"message\":[{\"type\":\"text\",\"data\":{\"text\":\"部署自检：QQ → NeroNet → OneBot 出站链路正常。这条由部署脚本直接发出。\"}}]}" \
  | head -c 400

echo
echo
echo "=== 2. bridge 状态 ==="
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 10 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | head -c 800

echo
echo
echo "=== 3. bridge 最新日志 ==="
tail -8 /root/qq-bridge/state/bridge.log
