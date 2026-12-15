#!/usr/bin/env bash
# 步骤 49：改 NeroNet unit 为直接托管 supervisor（不经过 start.sh 的一次性包装）
set -uo pipefail

echo "=== 1. 停掉所有 NeroNet ==="
systemctl stop neronet 2>/dev/null || true
sleep 2
pkill -f "neronet/app/index.mjs" 2>/dev/null || true
sleep 3
rm -f /home/qqbot/NeroNet/data/STOP /home/qqbot/NeroNet/data/RETRY
pgrep -af "neronet" | head -3 || echo "已清空"

echo
echo "=== 2. 重写 unit：直接跑 supervisor ==="
cat > /etc/systemd/system/neronet.service <<'EOF'
[Unit]
Description=NeroNet supervisor (OneBot v11 gateway for Linux QQ)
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
Environment=NERONET_NATIVE_DIR=/home/qqbot/NeroNet/native
WorkingDirectory=/home/qqbot/NeroNet
# 直接托管 supervisor 守护进程（start.sh 只是一次性包装，会 exit）
ExecStart=/home/qqbot/NeroNet/node /home/qqbot/NeroNet/app/index.mjs supervisor /home/qqbot/NeroNet/data
Restart=always
RestartSec=15
TimeoutStopSec=90
LimitNOFILE=65535
StandardOutput=append:/home/qqbot/NeroNet/data/supervisor.service.log
StandardError=append:/home/qqbot/NeroNet/data/supervisor.service.err.log

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
echo "unit 已更新"

echo
echo "=== 3. 启动 + 等待就绪 ==="
systemctl start neronet
for i in $(seq 1 20); do
  sleep 6
  st=$(curl -s --max-time 5 http://127.0.0.1:5100/status 2>/dev/null)
  if echo "$st" | grep -q '"ready":true'; then
    echo "就绪（第 $((i*6)) 秒）: $st"
    break
  fi
  echo "  等待中... $((i*6))s  $st"
done

echo
echo "=== 4. 服务状态 ==="
systemctl --no-pager --lines=0 status neronet 2>&1 | grep -E "●|Active:" | head -3
ss -lntp 2>/dev/null | grep -E ":3000|:3001" | head -3
