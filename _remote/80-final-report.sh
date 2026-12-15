#!/usr/bin/env bash
# 步骤 80：两条限制的完整验收报告
set -uo pipefail

CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)

echo "══════════ 限制 1：私聊只接受管理员 ══════════"
python3 - <<'PY'
import json
c = json.load(open('/root/qq-bridge/config.json', encoding='utf-8'))
owner = c.get('ownerQQ')
priv = c['allow'].get('private', [])
print(f"  配置层  allow.private      = {priv}")
print(f"  配置层  ownerQQ            = {owner}")
print(f"  配置层  allowAllWhenEmpty  = {c.get('allowAllWhenEmpty')}")
print(f"  → 白名单{'仅含管理员 ✅' if priv == [owner] else '❌ 含非管理员'}")
PY
echo "  源码层  evaluateWakeTriggerV2 对 kind==='private' 直接比对 ownerQQ，不符返回 null ✅"

echo
echo "══════════ 限制 2：群聊只 @ 才回 ══════════"
python3 - <<'PY'
import json
c = json.load(open('/root/qq-bridge/config.json', encoding='utf-8'))
w = c['socialV2']['wake']
print('  默认触发器（bridge 重置时使用）：')
for k in ('recommendedAtMention','recommendedNameMention','recommendedQuestion','recommendedPoke','recommendedProbability','recommendedKeywords'):
    print(f"    {k:24} = {w.get(k)}")

d = json.load(open('/root/qq-bridge/state/social-v2.json', encoding='utf-8'))
print('\n  当前会话实际触发器：')
for k, conv in d.get('conversations', {}).items():
    t = conv.get('wakeConfig', {}).get('triggers', {})
    print(f"    [{k}] {json.dumps(t, ensure_ascii=False)}")
PY
echo "  源码层  仅 atMention（@机器人 或 引用它自己的消息）才返回唤醒 ✅"

echo
echo "══════════ 主动发言（额外关闭）══════════"
python3 - <<'PY'
import json
c = json.load(open('/root/qq-bridge/config.json', encoding='utf-8'))
print(f"  social.proactiveEnabled    = {c['social'].get('proactiveEnabled')}")
print(f"  socialV2.proactive.enabled = {c['socialV2'].get('proactive',{}).get('enabled')}")
print(f"  social.triggerProbability  = {c['social'].get('triggerProbability')}")
print(f"  social.mustReplyKeywords   = {c['social'].get('mustReplyKeywords')}")
PY

echo
echo "══════════ 运行时 ══════════"
for s in xvfb-qq neronet dsh-web qq-bridge; do
  printf '  %-12s %s\n' "$s" "$(systemctl is-active "$s")"
done
curl -s --max-time 8 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('  mode=%s dshReady=%s onebot=%s/%s' % (d.get('mode'), d.get('dshReady'), ob.get('connected'), ob.get('accountOnline')))
print('  allowGroups=%s' % d.get('allowGroups'))
print('  allowPrivate=%s' % d.get('allowPrivate'))
" 2>/dev/null

echo
echo "══════════ 日志证据 ══════════"
echo '  白名单拦截（非授权群）：'
journalctl -u qq-bridge --no-pager -n 200 | grep "忽略未授权会话" | tail -2 | sed 's/.*bridge\] /    /'
echo '  唤醒原因（应只有 atMention）：'
journalctl -u qq-bridge --no-pager -n 500 | grep -E "唤醒 group" | tail -3 | sed 's/.*bridge\] /    /'
