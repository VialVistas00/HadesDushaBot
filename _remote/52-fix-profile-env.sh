#!/usr/bin/env bash
# 步骤 52：补齐 supervisor 需要的环境变量（deployment profile + run id）
set -uo pipefail

echo "=== 1. 找出 deployment profile 路径 ==="
ls -la /home/qqbot/NeroNet/data/*.json 2>/dev/null | head -10
echo "--- 内容 ---"
cat /home/qqbot/NeroNet/data/deployment.json 2>/dev/null | head -20

echo
echo "=== 2. 启动脚本里如何传 profile ==="
grep -n "NERONET_DEPLOYMENT_PROFILE" /home/qqbot/NeroNet/scripts/*.sh | head -5
grep -n "PROFILE=" /home/qqbot/NeroNet/scripts/start-neronet.sh | head -5

echo
echo "=== 3. 重写 unit，显式传 profile ==="
PROFILE_PATH=$(ls /home/qqbot/NeroNet/data/deployment.json 2>/dev/null | head -1)
echo "profile = $PROFILE_PATH"

cat > /etc/systemd/system/neronet.service <<EOF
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
Environment=NERONET_DEPLOYMENT_PROFILE=$PROFILE_PATH
Environment=NERONET_RUN_ID=systemd-run
WorkingDirectory=/home/qqbot/NeroNet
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
echo "unit 已更新（含 PROFILE）"

echo
echo "=== 4. 启动 ==="
systemctl start neronet
for i in $(seq 1 25); do
  sleep 6
  st=$(curl -s --max-time 5 http://127.0.0.1:5100/status 2>/dev/null)
  if echo "$st" | grep -q '"ready"'; then
    echo "就绪（$((i*6))s）: $(echo "$st" | head -c 250)"
    break
  fi
  [ $((i % 3)) -eq 0 ] && echo "  ${i}0s... $(echo "$st" | grep -oE '<h1>[^<]*</h1>' || echo '等待中')"
done

echo
echo "=== 5. 状态 ==="
systemctl --no-pager --lines=0 status neronet 2>&1 | grep -E "●|Active:"
ss -lntp 2>/dev/null | grep -E ":3000|:3001" | head -3
echo "--- 错误日志 ---"
tail -8 /home/qqbot/NeroNet/data/supervisor.service.err.log 2>/dev/null
