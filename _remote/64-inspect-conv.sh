#!/usr/bin/env bash
# 查看某会话完整状态 + 当前 actual 回复情况
set -uo pipefail
python3 - <<'PY'
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
c = d['conversations']['group:958971920']

print('=== 会话状态 ===')
print('mode     :', c['wakeConfig'].get('mode'))
print('infinite :', c['wakeConfig'].get('infinite'))
print('wakeCount:', c['wakeConfig'].get('wakeCount'))
print('lastWake :', c['wakeConfig'].get('lastWakeAt'))

print('\n=== 最近消息（全部）===')
for m in c.get('recentMessages', []):
    tag = '[我]' if m.get('isSelf') else ('[主]' if m.get('isOwner') else '    ')
    print(f"{tag} {m.get('sender','?'):>10} : {str(m.get('text'))[:60]}")
PY
