#!/usr/bin/env bash
# 步骤 75：去掉卡死的 ExecStartPre，改用简单依赖
set -uo pipefail

echo "=== 1. 强制停 ==="
systemctl stop qq-bridge 2>/dev/null || true
pkill -9 -f "src/bridge.js" 2>/dev/null || true
sleep 3
systemctl reset-failed qq-bridge 2>/dev/null || true

echo
echo "=== 2. 简化 unit（不用 ExecStartPre 等待）==="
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
ExecStartPre=-/bin/rm -f /root/qq-bridge/state/bridge.lock
ExecStart=/usr/bin/node /root/qq-bridge/src/bridge.js
Restart=always
RestartSec=20
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
echo "unit 已简化"

echo
echo "=== 3. 启动 ==="
systemctl start qq-bridge
sleep 22
systemctl is-active qq-bridge
journalctl -u qq-bridge --no-pager -n 10 | tail -10

echo
echo "=== 4. 状态 ==="
CT=$(cat /root/qq-bridge/state/console-token 2>/dev/null)
curl -s --max-time 8 http://127.0.0.1:3100/api/status -H "x-console-token: $CT" | python3 -c "
import json,sys
d=json.load(sys.stdin); ob=d.get('onebot',{})
print('mode=%s dshReady=%s onebot=%s/%s' % (d.get('mode'), d.get('dshReady'), ob.get('connected'), ob.get('accountOnline')))
" 2>/dev/null || echo "还未就绪"
