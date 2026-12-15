#!/usr/bin/env bash
# 步骤 39：写入 qq-bridge 配置（DSH 端口/模型、owner、allow 群）
set -uo pipefail

echo "=== 1. 写配置 ==="
python3 - <<'PY'
import json, shutil, time
p = '/home/qqbot/qq-bridge/config.json'
shutil.copy(p, p + '.bak-' + time.strftime('%Y%m%d-%H%M%S'))
c = json.load(open(p, encoding='utf-8'))

# DSH：web profile 默认端口（后面 systemd 固定 3080）
c.setdefault('dsh', {})
c['dsh']['baseUrl'] = 'http://127.0.0.1:3080'
c['dsh']['provider'] = 'deepseek-official'
c['dsh']['model'] = 'deepseek-v4.1-flash-1017'
c['dsh']['reasoningEffort'] = 'off'
c['dsh']['authToken'] = ''
c['dsh']['autoDiscoverPort'] = False

# 主人：先用占位，等用户给
c['ownerQQ'] = None

# 白名单：只开 958971920（不亲不爱故屎会）
c['allow'] = {
    'private': [],
    'groups': [958971920],
}
c['allowAllWhenEmpty'] = False

# 会话工作目录
c['sessionCwd'] = '/home/qqbot/qq-bridge/workspace'

# 代理预设
c['agentPreset'] = 'qq-chat'
c.setdefault('socialV2', {})
c['socialV2']['agentPreset'] = 'qq-chat-v2'
c['socialV2']['enabled'] = True

# 控制台
c['consolePort'] = 3100

json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('已写入')
PY

echo
echo "=== 2. 创建会话工作目录 ==="
mkdir -p /home/qqbot/qq-bridge/workspace
chown -R qqbot:qqbot /home/qqbot/qq-bridge

echo
echo "=== 3. 关键配置确认 ==="
python3 -c "
import json
c=json.load(open('/home/qqbot/qq-bridge/config.json'))
print('dsh.baseUrl     :', c['dsh']['baseUrl'])
print('dsh.model       :', c['dsh']['model'])
print('dsh.reasoning   :', c['dsh']['reasoningEffort'])
print('onebot.wsUrl    :', c['onebot']['wsUrl'])
print('onebot.httpUrl  :', c['onebot']['httpUrl'])
print('ownerQQ         :', c['ownerQQ'])
print('allow.groups    :', c['allow']['groups'])
print('agentPreset     :', c['agentPreset'])
print('socialV2.preset :', c['socialV2']['agentPreset'])
"
