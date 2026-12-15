#!/usr/bin/env bash
# 步骤 22：npm ci 安装 qq-bridge 依赖 + 检查 DSH 与 QQ 状态
set -uo pipefail

echo "=== 1. 当前状态总览 ==="
echo "--- dsh ---"
which dsh 2>/dev/null && dsh --version 2>&1 | head -2 || echo "未就绪"
tail -3 /tmp/dsh-install2.log 2>/dev/null
echo "--- QQ 登录 ---"
curl -s --max-time 8 http://127.0.0.1:5100/status 2>/dev/null | grep -oE '<h1>[^<]*</h1>|<p class="first">[^<]*</p>' | head -3
echo "--- 内存 ---"
free -m | head -3

echo
echo "=== 2. npm ci（后台执行，避免 SSH 断开）==="
cat > /tmp/npmci.sh <<'INNER'
#!/bin/bash
cd /home/qqbot/qq-bridge
echo "START $(date)" > /tmp/npmci.log
npm ci --registry https://registry.npmmirror.com --no-audit --no-fund >> /tmp/npmci.log 2>&1
echo "EXIT_CODE=$?" >> /tmp/npmci.log
echo "DONE $(date)" >> /tmp/npmci.log
chown -R qqbot:qqbot /home/qqbot/qq-bridge
INNER
chmod +x /tmp/npmci.sh
setsid nohup /tmp/npmci.sh > /dev/null 2>&1 &
echo "已提交 npm ci"

sleep 45
echo
echo "=== 3. npm ci 进度 ==="
tail -12 /tmp/npmci.log 2>/dev/null
