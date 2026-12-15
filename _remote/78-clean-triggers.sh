#!/usr/bin/env bash
# 步骤 78：整理 state 里的触发器（与硬闸保持一致，避免误读）
set -uo pipefail

systemctl stop qq-bridge 2>/dev/null || true
sleep 2

cp /root/qq-bridge/state/social-v2.json /root/qq-bridge/state/social-v2.json.bak-$(date +%Y%m%d-%H%M%S)

python3 - <<'PY'
import json
p = '/root/qq-bridge/state/social-v2.json'
d = json.load(open(p, encoding='utf-8'))
for key, conv in d.get('conversations', {}).items():
    if not key.startswith('group:'):
        continue
    wc = conv.setdefault('wakeConfig', {})
    wc['triggers'] = {
        'atMention': True,
        'nameMention': False,
        'speakerIds': [],
        'keywords': [],
        'question': False,
        'poke': False,
        'anyMessage': False,
        'probability': 0,
    }
    print(f'{key}: 已统一为「仅 @」')
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
PY

echo
systemctl start qq-bridge
sleep 20
systemctl is-active qq-bridge
journalctl -u qq-bridge --no-pager -n 6 | tail -6

echo
echo "=== 复查 ==="
python3 - <<'PY'
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
for k, c in d.get('conversations', {}).items():
    t = c.get('wakeConfig', {}).get('triggers', {})
    print(f'[{k}] {json.dumps(t, ensure_ascii=False)}')
PY
