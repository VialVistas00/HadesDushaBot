#!/usr/bin/env bash
set -uo pipefail
echo "=== 1. 近 8 分钟全量日志（去掉授权拒绝）==="
journalctl -u qq-bridge --since "-8min" --no-pager 2>/dev/null | grep -vE "忽略未授权" | tail -30

echo
echo "=== 2. 被忽略的会话统计 ==="
journalctl -u qq-bridge --since "-8min" --no-pager 2>/dev/null | grep "忽略未授权" | sed 's/.*忽略/忽略/' | sort | uniq -c | head

echo
echo "=== 3. 当前白名单 ==="
python3 -c "import json; d=json.load(open('/root/qq-bridge/config.json',encoding='utf-8')); print(' allow.groups =', d['allow']['groups']); print(' deny.groups =', d['deny']['groups']); print(' socialV2.enabled =', d['socialV2']['enabled'])"

echo
echo "=== 4. 模式 ==="
cat /root/qq-bridge/state/mode.json 2>/dev/null; echo
python3 -c "
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
print(' paused =', d.get('paused'))
conv = d.get('conversations', {})
print(' 会话数 =', len(conv))
for k in list(conv)[:3]:
    v = conv[k]
    print(f'  {k}: wakeMode={v.get(\"wakeConfig\",{}).get(\"mode\")} paused={v.get(\"paused\")}')
"

echo
echo "=== 5. 群消息确认发送成功 ==="
curl -s --max-time 20 -H "Authorization: Bearer REDACTED_BEARER" \
  "http://127.0.0.1:3000/get_group_msg_history?group_id=433850751&count=5" > /tmp/h5.json
python3 - <<'PY'
import json, time
d = json.load(open('/tmp/h5.json', encoding='utf-8'))
for m in d.get('data', {}).get('messages', []):
    t = time.strftime('%H:%M:%S', time.localtime(m.get('time', 0)))
    uid = str(m.get('user_id'))
    txt = ''
    for s in (m.get('message') or []):
        if s.get('type') == 'text':
            txt += s['data'].get('text', '')
        elif s.get('type') == 'at':
            txt += '@' + str(s['data'].get('qq')) + ' '
    print(f'  {t} {uid:>12} {txt[:80]}')
PY
