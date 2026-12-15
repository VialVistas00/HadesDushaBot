#!/usr/bin/env bash
# 步骤 59：更新 bridge unit（带就绪等待）+ 全面检查配置
set -uo pipefail

echo "=== 1. 更新 qq-bridge unit ==="
cat > /etc/systemd/system/qq-bridge.service <<'EOF'
[Unit]
Description=qq-bridge (QQ <-> DSH bridge)
After=dsh-web.service neronet.service
Wants=dsh-web.service neronet.service

[Service]
Type=simple
User=root
Environment=HOME=/root
Environment=PATH=/usr/local/bin:/usr/bin:/bin
WorkingDirectory=/root/qq-bridge
ExecStartPre=/bin/bash -c 'for i in $(seq 1 60); do curl -sf --max-time 3 http://127.0.0.1:5100/status 2>/dev/null | grep -q "\"ready\":true" && exit 0; sleep 3; done; exit 0'
ExecStartPre=-/bin/rm -f /root/qq-bridge/state/bridge.lock
ExecStart=/usr/bin/node /root/qq-bridge/src/bridge.js
Restart=always
RestartSec=15
TimeoutStartSec=300
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
echo "已更新（下次重启生效，当前进程不受影响）"

echo
echo "=== 2. 配置总览 ==="
python3 - <<'PY'
import json
c = json.load(open('/root/qq-bridge/config.json'))
def show(k, v, ind=''):
    print(f'{ind}{k}: {v}')
print('--- DSH ---')
for k in ('baseUrl','provider','model','reasoningEffort','autoDiscoverPort'):
    show(k, c['dsh'].get(k))
print('--- OneBot ---')
for k in ('provider','wsUrl','httpUrl'):
    show(k, c['onebot'].get(k))
print('--- 权限 ---')
show('ownerQQ', c.get('ownerQQ'))
show('allow.private', c['allow'].get('private'))
show('allow.groups', c['allow'].get('groups'))
show('allowAllWhenEmpty', c.get('allowAllWhenEmpty'))
print('--- 模式 ---')
show('agentPreset', c.get('agentPreset'))
show('socialV2.agentPreset', c.get('socialV2',{}).get('agentPreset'))
show('consolePort', c.get('consolePort'))
PY

echo
echo "=== 3. DSH 预设是否已注册 ==="
dsh web --dump-config 2>/dev/null | grep -cE "qq-chat" && echo "预设条目已存在"
ls /root/.dsh/plugins/qq-agent-presets/presets/ 2>/dev/null

echo
echo "=== 4. 控制台 token ==="
cat /root/qq-bridge/state/console-token 2>/dev/null
