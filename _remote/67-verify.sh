#!/usr/bin/env bash
# 步骤 67：核验两条限制的完整生效状态
set -uo pipefail

echo "════════ 限制 1：私聊只接受管理员 ════════"
python3 - <<'PY'
import json
c = json.load(open('/root/qq-bridge/config.json', encoding='utf-8'))
owner = c.get('ownerQQ')
priv = c['allow'].get('private', [])
print(f'  ownerQQ           : {owner}')
print(f'  allow.private     : {priv}')
print(f'  allowAllWhenEmpty : {c.get("allowAllWhenEmpty")}')
ok = (priv == [owner]) and c.get('allowAllWhenEmpty') is False
print(f'  → 私聊白名单仅含管理员: {"✅ 是" if ok else "❌ 否"}')
others = [x for x in priv if x != owner]
print(f'  → 其他用户私聊: {"会被 allow 过滤，bridge 不处理" if not others else "❌ 有非管理员"}')
PY

echo
echo "════════ 限制 2：群聊只 @ 才回 ════════"
python3 - <<'PY'
import json
d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
for key, conv in d.get('conversations', {}).items():
    if not key.startswith('group:'):
        continue
    t = conv.get('wakeConfig', {}).get('triggers', {})
    print(f'\n  [{key}]')
    for k in ('atMention','nameMention','keywords','question','poke','anyMessage','probability','speakerIds'):
        v = t.get(k)
        mark = '✅' if (k == 'atMention' and v is True) or (k != 'atMention' and not v) else '❌'
        print(f'    {mark} {k:12} = {v}')
    only_at = t.get('atMention') is True and not t.get('nameMention') and not t.get('keywords') \
              and not t.get('question') and not t.get('poke') and not t.get('anyMessage') \
              and not t.get('probability') and not t.get('speakerIds')
    print(f'    → 仅 @ 触发: {"✅ 是" if only_at else "❌ 否"}')
PY

echo
echo "════════ 附加：主动发言已关闭 ════════"
python3 - <<'PY'
import json
c = json.load(open('/root/qq-bridge/config.json', encoding='utf-8'))
s = c.get('social', {})
sv2 = c.get('socialV2', {})
print(f"  social.proactiveEnabled    = {s.get('proactiveEnabled')}")
print(f"  socialV2.proactive.enabled = {sv2.get('proactive',{}).get('enabled')}")
print(f"  social.triggerProbability  = {s.get('triggerProbability')}")
ok = s.get('proactiveEnabled') is False and sv2.get('proactive',{}).get('enabled') is False
print(f'  → 不会主动发言: {"✅ 是" if ok else "❌ 否"}')
PY

echo
echo "════════ 服务状态 ════════"
for s in xvfb-qq neronet dsh-web qq-bridge; do
  printf '  %-12s %s\n' "$s" "$(systemctl is-active "$s")"
done

echo
echo "════════ bridge 运行态 ════════"
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 5 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('  mode=%s dshReady=%s onebot=%s/%s' % (d.get('mode'), d.get('dshReady'), ob.get('connected'), ob.get('accountOnline')))
print('  ownerQQ=%s' % d.get('ownerQQ'))
print('  allowGroups=%s' % d.get('allowGroups'))
print('  allowPrivate=%s' % d.get('allowPrivate'))
"
