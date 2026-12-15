#!/usr/bin/env bash
set -uo pipefail
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw
sleep 12
MARK=$(date '+%Y-%m-%d %H:%M:%S')
echo "标记: $MARK  —— 发私聊探针"
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "http://127.0.0.1:3000/send_private_msg" \
  -d '{"user_id":2733450423,"message":[{"type":"text","data":{"text":"探针A"}}]}' | head -c 80
echo
sleep 10
echo "  私聊后日志:"
journalctl -u qq-bridge --since "$MARK" --no-pager 2>/dev/null | tail -5

echo
echo "=== 从群里 @ 提问 ==="
MARK2=$(date '+%Y-%m-%d %H:%M:%S')
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "http://127.0.0.1:3000/send_group_msg" \
  -d '{"group_id":433850751,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 罗摩形态怎么解锁？"}}]}' | head -c 110
echo

echo
echo "=== 观察 180s ==="
for i in 1 2 3 4; do
  sleep 45
  echo "  --- ${i} ---"
  journalctl -u qq-bridge --since "$MARK2" --no-pager 2>/dev/null | grep -vE "sticker" | tail -3
done

echo
echo "=== 回复 ==="
curl -s --max-time 25 -H "Authorization: Bearer $TOK" \
  "http://127.0.0.1:3000/get_group_msg_history?group_id=433850751&count=10" > /tmp/g.json
python3 - <<'PY'
import json, time
d = json.load(open('/tmp/g.json', encoding='utf-8'))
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
