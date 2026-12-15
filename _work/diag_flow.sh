#!/usr/bin/env bash
set -uo pipefail
echo "=== 1. 桥接是否收到过该群消息（历史统计）==="
for g in 433850751 958971920; do
  n=$(journalctl -u qq-bridge --since "-2h" --no-pager 2>/dev/null | grep -c "$g")
  echo "  $g 相关日志行: $n"
done

echo
echo "=== 2. 近 2h 内出现过哪些会话 key ==="
journalctl -u qq-bridge --since "-2h" --no-pager 2>/dev/null \
  | grep -oE '(group|private):[0-9]+' | sort | uniq -c | sort -rn | head -10

echo
echo "=== 3. OneBot 侧：能否拉到该群成员（说明适配层认识这个群）==="
curl -s --max-time 20 -H "Authorization: Bearer REDACTED_BEARER" \
  "http://127.0.0.1:3000/get_group_member_list?group_id=433850751" \
  | head -c 200
echo

echo
echo "=== 4. 测试：发一条普通消息，看桥接是否收到 ==="
MARK=$(date '+%Y-%m-%d %H:%M:%S')
curl -s --max-time 20 -H "Authorization: Bearer REDACTED_BEARER" \
  -H 'Content-Type: application/json' -X POST "http://127.0.0.1:3000/send_group_msg" \
  -d '{"group_id":433850751,"message":[{"type":"text","data":{"text":"[探针] 测试消息"}}]}' | head -c 100
echo
echo "  等待 6s…"
sleep 6
echo "  桥接在标记后的日志："
journalctl -u qq-bridge --since "$MARK" --no-pager 2>/dev/null | tail -8

echo
echo "=== 5. NeroNet 自身的消息日志（QQ 输出）==="
ls -la /home/qqbot/NeroNet/data/qq-output.log 2>/dev/null
tail -5 /home/qqbot/NeroNet/data/qq-output.log 2>/dev/null | cut -c1-150
