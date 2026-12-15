#!/usr/bin/env bash
# 重装 DSH（带超时与重试，避开 SSH 长连接断开）
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "=== 当前 npm 进程 ==="
pgrep -af "npm i" || echo "无残留"

echo
echo "=== 清理可能的残留 ==="
pkill -f "npm i -g @deepseek-ai/dsh" 2>/dev/null || true
sleep 2

echo
echo "=== 确认 registry ==="
npm config get registry

echo
echo "=== 后台安装 DSH（nohup，脱离 SSH 会话）==="
cat > /tmp/install-dsh.sh <<'INNER'
#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
echo "START $(date)" > /tmp/dsh-install.log
npm i -g @deepseek-ai/dsh@0.2.2-rc.5 >> /tmp/dsh-install.log 2>&1
echo "EXIT_CODE=$?" >> /tmp/dsh-install.log
echo "DONE $(date)" >> /tmp/dsh-install.log
INNER
chmod +x /tmp/install-dsh.sh
setsid nohup /tmp/install-dsh.sh > /dev/null 2>&1 &
echo "已提交，PID=$!"
sleep 20
echo
echo "=== 20 秒后进度 ==="
tail -5 /tmp/dsh-install.log 2>/dev/null
ps aux | grep -c "[n]pm i -g"
