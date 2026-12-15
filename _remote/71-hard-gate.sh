#!/usr/bin/env bash
# 步骤 71：直接在源码层实现「仅 @ 回复」的硬闸
#  - 群聊：只有 atMention（@ 或引用自己）才进入唤醒判定
#  - 私聊：非 owner 一律不唤醒
set -uo pipefail

SRC=/root/qq-bridge/src/bridge.js
BAK=$SRC.bak-$(date +%Y%m%d-%H%M%S)
cp $SRC $BAK
echo "备份: $BAK"

echo
echo "=== 1. 定位 evaluateWakeTriggerV2 开头 ==="
grep -n 'function evaluateWakeTriggerV2' $SRC

echo
echo "=== 2. 注入硬闸 ==="
python3 - <<'PY'
import re
p = '/root/qq-bridge/src/bridge.js'
s = open(p, encoding='utf-8').read()

old = "  function evaluateWakeTriggerV2(key, st, event, kind, textContent, plainContent, quoteTargetIsSelf) {\n    if (kind === 'private') return 'private';\n"

new = """  function evaluateWakeTriggerV2(key, st, event, kind, textContent, plainContent, quoteTargetIsSelf) {
    // ── 部署者硬闸（2026-11-25）────────────────────────────────────────────
    // 规则 1：私聊只接受管理员（ownerQQ），其他任何人私聊都不唤醒。
    // 规则 2：群聊只有 @ 机器人（或被引用的消息是它自己）才唤醒；
    //         昵称关键词、问句、拍一拍、概率、指名发言一律不唤醒。
    // 这两条写在判定函数入口，任何会话级配置都无法覆盖。
    if (kind === 'private') {
      const privateUid = String(event?.user_id ?? event?.sender?.user_id ?? '');
      const ownerUid = String((typeof cfg !== 'undefined' && cfg?.ownerQQ) || '');
      if (!ownerUid || privateUid !== ownerUid) return null;
      return 'private';
    }
    const _atSelf = Array.isArray(event?.message) && event.message.some((seg) => seg?.type === 'at' && String(seg.data?.qq) === String(event?.self_id ?? ''));
    if (!(_atSelf || quoteTargetIsSelf)) return null;
    return 'atMention';
  }

  function __disabledOriginalTrigger(key, st, event, kind, textContent, plainContent, quoteTargetIsSelf) {
    if (kind === 'private') return 'private';
"""

if old not in s:
    print('❌ 没找到目标代码，未修改')
    raise SystemExit(1)

s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('✅ 已注入硬闸')
PY

echo
echo "=== 3. 语法检查 ==="
/usr/bin/node --check $SRC && echo "语法 OK"

echo
echo "=== 4. 重启 bridge ==="
systemctl restart qq-bridge
sleep 18
journalctl -u qq-bridge --no-pager -n 8 | tail -8
