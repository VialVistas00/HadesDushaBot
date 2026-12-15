#!/usr/bin/env bash
# 步骤 58：端到端真实测试 —— 群聊里发消息，观察机器人响应
set -uo pipefail

TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')
GROUP=958971920
OWNER=2733450423

BASE=$(wc -l < /root/qq-bridge/state/bridge.log 2>/dev/null || echo 0)
echo "日志基线: $BASE 行"

echo
echo "=== 1. 在当前会话里发一条（模拟 owner 私聊）==="
# 检查 DSH 会话是否已存在
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 10 "http://127.0.0.1:3100/api/socialV2/sessions" -H "x-console-token: $CT" 2>/dev/null | head -c 500
echo

echo
echo "=== 2. 用 OneBot 向群里发一条（触发被动模式观察）==="
curl -s --max-time 20 -X POST http://127.0.0.1:3000/send_group_msg \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"group_id\":$GROUP,\"message\":[{\"type\":\"text\",\"data\":{\"text\":\"部署自检：链路已通。\"}}]}" | head -c 300

echo
echo
echo "=== 3. 查看 bridge 日志新增 ==="
sleep 3
tail -n +$((BASE+1)) /root/qq-bridge/state/bridge.log 2>/dev/null | head -20
