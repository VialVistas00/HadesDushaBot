#!/usr/bin/env bash
# 步骤 48：安装 systemd 服务并切换为常驻
set -uo pipefail

echo "=== 1. 停掉手工启动的进程 ==="
pkill -f "src/bridge.js" 2>/dev/null || true
pkill -f "dsh web" 2>/dev/null || true
sleep 3
echo "已停止手工进程"

echo
echo "=== 2. 安装 service 文件 ==="
mkdir -p /tmp/svc
cat > /etc/systemd/system/xvfb-qq.service <<'EOF'
[Unit]
Description=Xvfb virtual display :99 for QQ
After=network-online.target

[Service]
Type=simple
User=qqbot
Group=qqbot
Environment=HOME=/home/qqbot
ExecStartPre=-/bin/rm -f /tmp/.X99-lock /tmp/.X11-unix/X99
ExecStart=/usr/bin/Xvfb :99 -screen 0 1366x850x24 -ac +extension GLX +render -noreset
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/systemd/system/neronet.service <<'EOF'
[Unit]
Description=NeroNet (OneBot v11 gateway for Linux QQ)
After=xvfb-qq.service network-online.target
Requires=xvfb-qq.service
Wants=network-online.target

[Service]
Type=simple
User=qqbot
Group=qqbot
Environment=DISPLAY=:99
Environment=HOME=/home/qqbot
Environment=NERONET_WEBUI_BOOTSTRAP_PASSWORD=REDACTED_PLACEHOLDER
WorkingDirectory=/home/qqbot/NeroNet
ExecStart=/home/qqbot/NeroNet/start.sh --wait 120
ExecStop=/home/qqbot/NeroNet/stop.sh
Restart=on-failure
RestartSec=15
TimeoutStartSec=300
TimeoutStopSec=60
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/systemd/system/dsh-web.service <<'EOF'
[Unit]
Description=DeepSeek Harness Web (dsh web :3080)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=root
Environment=HOME=/root
Environment=PATH=/usr/local/bin:/usr/bin:/bin
Environment=DEEPSEEK_API_KEY=REDACTED_PLACEHOLDER
WorkingDirectory=/root
ExecStart=/usr/bin/dsh web --port 3080 --host 127.0.0.1 --no-open
Restart=on-failure
RestartSec=10
TimeoutStartSec=180

[Install]
WantedBy=multi-user.target
EOF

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
RestartSec=15
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
echo "已安装 4 个 service"

echo
echo "=== 3. 启用并启动 ==="
systemctl enable xvfb-qq neronet dsh-web qq-bridge 2>&1 | tail -5

# Xvfb 与 NeroNet 已在跑，先接管
pkill -f "Xvfb :99" 2>/dev/null || true
pkill -f "neronet/app/index.mjs" 2>/dev/null || true
sleep 3

systemctl start xvfb-qq
sleep 3
systemctl start neronet
echo "等待 NeroNet 就绪..."
sleep 40

systemctl start dsh-web
sleep 25

systemctl start qq-bridge
sleep 20

echo
echo "=== 4. 服务状态 ==="
systemctl --no-pager --lines=0 status xvfb-qq neronet dsh-web qq-bridge 2>&1 | grep -E "●|Active:" | head -20

echo
echo "=== 5. 端口 ==="
ss -lntp 2>/dev/null | grep -E ":3000|:3001|:3080|:3100" | head -6
