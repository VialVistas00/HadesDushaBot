#!/usr/bin/env bash
# 步骤 79：改默认触发器（config.json 里的 socialV2.wake.recommended*）
# 让 bridge 无论怎么重置，默认值都只有 atMention
set -uo pipefail

cp /root/qq-bridge/config.json /root/qq-bridge/config.json.bak-$(date +%Y%m%d-%H%M%S)

python3 - <<'PY'
import json
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))
w = c['socialV2']['wake']

w['recommendedNameMention'] = False
w['recommendedQuestion'] = False
w['recommendedPoke'] = False
w['recommendedProbability'] = 0
w['recommendedKeywords'] = []
w['recommendedAtMention'] = True

# 关闭沉睡前观察窗口对配置写入的阻碍（保留逻辑，但缩短为 1 秒）
c['socialV2']['wake']['preSleepWaitEnabled'] = False

# 默认关键词也清空（顶层 social.mustReplyKeywords 会强制回复）
c.setdefault('social', {})['mustReplyKeywords'] = []

json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('recommendedAtMention :', w['recommendedAtMention'])
print('recommendedNameMention:', w['recommendedNameMention'])
print('recommendedQuestion  :', w['recommendedQuestion'])
print('recommendedPoke      :', w['recommendedPoke'])
print('recommendedProbability:', w['recommendedProbability'])
print('recommendedKeywords  :', w['recommendedKeywords'])
print('preSleepWaitEnabled  :', w['preSleepWaitEnabled'])
PY

echo
echo "=== 重启并验证 ==="
systemctl restart qq-bridge
sleep 20
systemctl is-active qq-bridge

echo
echo "=== 重置后的触发器（应为仅 @）==="
sleep 5
python3 - <<'PY'
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
for k, c in d.get('conversations', {}).items():
    t = c.get('wakeConfig', {}).get('triggers', {})
    only_at = t.get('atMention') is True and not t.get('nameMention') and not t.get('keywords') \
              and not t.get('question') and not t.get('poke') and not t.get('anyMessage') \
              and not t.get('probability')
    print(f'[{k}] 仅@={only_at}')
    print('  ', json.dumps(t, ensure_ascii=False)[:200])
PY
