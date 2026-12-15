#!/usr/bin/env bash
# 步骤 65：落实两条限制
#  1) 群聊只有 @ 才触发（关掉 nameMention / question / keywords / poke / probability）
#  2) 私聊只接受管理员（ownerQQ）
set -uo pipefail

echo "=== 1. 备份 ==="
cp /root/qq-bridge/config.json /root/qq-bridge/config.json.bak-$(date +%Y%m%d-%H%M%S)
cp /root/qq-bridge/state/social-v2.json /root/qq-bridge/state/social-v2.json.bak-$(date +%Y%m%d-%H%M%S)

echo
echo "=== 2. 写入每个群的触发器：只留 atMention ==="
python3 - <<'PY'
import json

p = '/root/qq-bridge/state/social-v2.json'
d = json.load(open(p, encoding='utf-8'))

for key, conv in d.get('conversations', {}).items():
    if not key.startswith('group:'):
        continue
    wc = conv.setdefault('wakeConfig', {})
    wc['triggers'] = {
        'atMention': True,      # 唯一的触发条件：@ 机器人 或 引用它的消息
        'nameMention': False,   # 关：不再按昵称文字触发
        'speakerIds': [],
        'keywords': [],         # 关：不再按关键词触发
        'question': False,      # 关：不再按「问句」触发
        'poke': False,          # 关：拍一拍不唤醒
        'anyMessage': False,
        'probability': 0,       # 关：不再随机接话
    }
    print(f'{key}: 触发器已收紧为「仅 @」')

json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
PY

echo
echo "=== 3. 私聊只留管理员 ==="
python3 - <<'PY'
import json
p = '/root/qq-bridge/config.json'
c = json.load(open(p, encoding='utf-8'))
owner = c.get('ownerQQ')
c['allow']['private'] = [owner] if owner else []
c['allowAllWhenEmpty'] = False
# 显式拒绝名单兜底（防止以后误加白名单）
c.setdefault('deny', {})
c['deny'] = {'private': [], 'groups': []}
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('allow.private =', c['allow']['private'])
print('ownerQQ       =', owner)
print('allowAllWhenEmpty =', c['allowAllWhenEmpty'])
PY

echo
echo "=== 4. 重启 bridge 生效 ==="
systemctl restart qq-bridge
sleep 20
journalctl -u qq-bridge --no-pager -n 10 | tail -10
