#!/usr/bin/env bash
set -uo pipefail
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw
sleep 10
MARK=$(date '+%Y-%m-%d %H:%M:%S')
echo "标记: $MARK"

echo "=== 发送 @ 提问 ==="
curl -s --max-time 20 -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' \
  -X POST "http://127.0.0.1:3000/send_group_msg" \
  -d '{"group_id":433850751,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 罗摩形态怎么解锁？"}}]}' | head -c 110
echo

echo
echo "=== 观察 200s ==="
for i in 1 2 3 4 5; do
  sleep 40
  echo "  --- ${i}0s ---"
  journalctl -u qq-bridge --since "$MARK" --no-pager 2>/dev/null | grep -vE "sticker" | tail -3
done

echo
echo "=== 回复 ==="
curl -s --max-time 25 -H "Authorization: Bearer $TOK" \
  "http://127.0.0.1:3000/get_group_msg_history?group_id=433850751&count=12" > /tmp/f.json
python3 - <<'PY'
import json, time
d = json.load(open('/tmp/f.json', encoding='utf-8'))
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

echo
echo "=== 内存 ==="
free -m | sed -n 2p
