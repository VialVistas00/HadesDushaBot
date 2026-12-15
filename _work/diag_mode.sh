#!/usr/bin/env bash
set -uo pipefail
echo "=== 1. NeoNet app 目录里是否有 README/docs 说明 snapshot 模式 ==="
ls /home/qqbot/NeroNet/docs/ 2>/dev/null
grep -ril "snapshot" /home/qqbot/NeroNet/docs/ 2>/dev/null | head -3

echo
echo "=== 2. 用 get_group_msg_history 确认消息确实到了 NeoNet（说明 QQ→NeoNet 通，只是没推送 ws）==="
curl -s --max-time 20 -H "Authorization: Bearer REDACTED_BEARER" \
  "http://127.0.0.1:3000/get_group_msg_history?group_id=433850751&count=3" \
  | python3 -c "
import sys, json, time
d = json.load(sys.stdin)
for m in d.get('data',{}).get('messages',[])[-3:]:
    t = time.strftime('%H:%M:%S', time.localtime(m.get('time',0)))
    txt = ''.join(s['data'].get('text','') for s in (m.get('message') or []) if s.get('type')=='text')
    print(f'  {t} {txt[:60]}')
"

echo
echo "=== 3. ws 连接是 Universal 角色，但可能需要在 WebUI 里手动开启推送 ==="
echo "  webui.json:"
cat /home/qqbot/NeroNet/data/config/webui.json 2>/dev/null
echo
echo "  runtime.json:"
cat /home/qqbot/NeroNet/data/config/runtime.json 2>/dev/null

echo
echo "=== 4. NeoNet 是否有 'snapshot' 含义的说明（搜 app 源码）==="
grep -o 'snapshot[^,}]*' /home/qqbot/NeroNet/app/index.mjs 2>/dev/null | head -5
