#!/usr/bin/env bash
set -uo pipefail
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw

echo "=== 等待桥接连上 OneBot ==="
for i in $(seq 1 20); do
  if journalctl -u qq-bridge --since "-3min" --no-pager 2>/dev/null | grep -q "OneBot 已连接"; then
    echo "  已连接"; break
  fi
  sleep 5
done
sleep 10

echo
echo "=== 私聊探针（决定性）==="
MARK=$(date '+%Y-%m-%d %H:%M:%S')
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "http://127.0.0.1:3000/send_private_msg" \
  -d '{"user_id":2733450423,"message":[{"type":"text","data":{"text":"探针B"}}]}' | head -c 80
echo
sleep 12
echo "  私聊后日志:"
journalctl -u qq-bridge --since "$MARK" --no-pager 2>/dev/null | tail -6

echo
echo "=== 群里 @ 提问 ==="
MARK2=$(date '+%Y-%m-%d %H:%M:%S')
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "http://127.0.0.1:3000/send_group_msg" \
  -d '{"group_id":433850751,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 罗摩形态怎么解锁？"}}]}' | head -c 110
echo

echo
echo "=== 观察 200s ==="
for i in 1 2 3 4 5; do
  sleep 40
  echo "  --- ${i} ---"
  journalctl -u qq-bridge --since "$MARK2" --no-pager 2>/dev/null | grep -vE "sticker" | tail -3
done

echo
echo "=== 回复 ==="
curl -s --max-time 25 -H "Authorization: Bearer $TOK" \
  "http://127.0.0.1:3000/get_group_msg_history?group_id=433850751&count=10" > /tmp/z.json
python3 - <<'PY'
import json, time
d = json.load(open('/tmp/z.json', encoding='utf-8'))
found = False
for m in d.get('data', {}).get('messages', []):
    if str(m.get('user_id')) != '3040423776':
        continue
    t = time.strftime('%H:%M:%S', time.localtime(m.get('time', 0)))
    txt = ''.join(s['data'].get('text', '') for s in (m.get('message') or [])
                  if s.get('type') == 'text')
    if txt.strip():
        found = True
        print(f'--- {t} ---')
        print(txt[:900])
if not found:
    print('(未发言)')
PY
