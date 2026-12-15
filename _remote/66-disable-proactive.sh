#!/usr/bin/env bash
# 步骤 66：关掉主动发言通道（proactive）
set -uo pipefail

echo "=== 1. 当前 proactive 相关配置 ==="
python3 - <<'PY'
import json
c = json.load(open('/root/qq-bridge/config.json', encoding='utf-8'))
print('social.proactiveEnabled  :', c.get('social', {}).get('proactiveEnabled'))
print('socialV2.proactive       :', json.dumps(c.get('socialV2', {}).get('proactive'), ensure_ascii=False))
PY

echo
echo "=== 2. 关闭两处 proactive ==="
python3 - <<'PY'
import json
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))

c.setdefault('social', {})['proactiveEnabled'] = False

sv2 = c.setdefault('socialV2', {})
pr = sv2.setdefault('proactive', {})
pr['enabled'] = False
pr['probability'] = 0

# 同时关掉「主动接话」相关的随机行为
c['social']['triggerProbability'] = 0
c['social']['idleRetryProbability'] = 0
c['social']['skipProbability'] = 0

json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('social.proactiveEnabled   -> false')
print('socialV2.proactive.enabled-> false')
print('social.triggerProbability -> 0')
print('social.idleRetryProbability-> 0')
PY

echo
echo "=== 3. 重启 ==="
systemctl restart qq-bridge
sleep 18
journalctl -u qq-bridge --no-pager -n 6 | tail -6
