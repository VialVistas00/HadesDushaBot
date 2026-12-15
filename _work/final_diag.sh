#!/usr/bin/env bash
set -uo pipefail
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw

echo "=== 决定性验证：桥接能否收到【私聊】消息 ==="
MARK=$(date '+%Y-%m-%d %H:%M:%S')
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "http://127.0.0.1:3000/send_private_msg" \
  -d '{"user_id":2733450423,"message":[{"type":"text","data":{"text":"[探针]私聊测试"}}]}' | head -c 110
echo
sleep 12
echo "  私聊发送后桥接日志:"
journalctl -u qq-bridge --since "$MARK" --no-pager 2>/dev/null | tail -6

echo
echo "=== 桥接累计收到的消息事件统计（整个运行期）==="
journalctl -u qq-bridge --since "today" --no-pager 2>/dev/null \
  | grep -cE "计划唤醒|唤醒 group|唤醒 private" | sed 's/^/  唤醒相关: /'
echo "  各时段收到消息的痕迹:"
journalctl -u qq-bridge --since "today" --no-pager 2>/dev/null \
  | grep -E "\[reserved2\]" | tail -8 | cut -c1-120

echo
echo "=== NeoNet 是否在 'snapshot' 模式（不实时推送）==="
grep -o '"mode": *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json
