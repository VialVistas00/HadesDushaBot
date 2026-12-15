#!/usr/bin/env bash
set -uo pipefail
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw
MARK=$(date '+%Y-%m-%d %H:%M:%S')
echo "标记时间: $MARK"

echo
echo "=== 发送 @ 消息 ==="
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "http://127.0.0.1:3000/send_group_msg" \
  -d '{"group_id":433850751,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 测试唤醒"}}]}' | head -c 120
echo

echo
echo "=== 等 15s 后看桥接日志 ==="
sleep 15
journalctl -u qq-bridge --since "$MARK" --no-pager 2>/dev/null | tail -15

echo
echo "=== 桥接是否订阅了该群（看 ws 收到的原始帧）==="
journalctl -u qq-bridge --since "-30min" --no-pager 2>/dev/null | grep -E "收到|message|event" | tail -5 | cut -c1-140

echo
echo "=== NeroNet 是否把该群屏蔽 ==="
grep -iE "433850751|ignore|mute|屏蔽" /home/qqbot/NeroNet/data/config/*.json 2>/dev/null | head -5 || echo "  config 无相关"
