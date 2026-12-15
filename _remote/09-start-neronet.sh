#!/usr/bin/env bash
# 步骤 9：启动 Xvfb 虚拟显示 + NeroNet（拉起 Linux QQ 登录界面）
set -uo pipefail

echo "=== 1. 启动 Xvfb (:99, 1366x850) ==="
if pgrep -f "Xvfb :99" >/dev/null 2>&1; then
  echo "Xvfb :99 已在运行"
else
  # 清掉可能残留的锁
  rm -f /tmp/.X99-lock /tmp/.X11-unix/X99 2>/dev/null || true
  su - qqbot -c "nohup Xvfb :99 -screen 0 1366x850x24 -ac +extension GLX +render -noreset > /tmp/xvfb.log 2>&1 &"
  sleep 3
fi
pgrep -af "Xvfb :99" || { echo "!!! Xvfb 启动失败"; cat /tmp/xvfb.log; exit 1; }
ls -l /tmp/.X11-unix/X99 2>/dev/null

echo
echo "=== 2. 清理可能残留的 QQ/NeroNet 进程 ==="
pkill -u qqbot -f "/opt/QQ/qq" 2>/dev/null || true
pkill -u qqbot -f "neronet" 2>/dev/null || true
sleep 2

echo
echo "=== 3. 启动 NeroNet（后台，等待就绪 120s）==="
su - qqbot -c "cd /home/qqbot/NeroNet && DISPLAY=:99 NERONET_WEBUI_BOOTSTRAP_PASSWORD='REDACTED_PLACEHOLDER' nohup ./start.sh --wait 120 > /tmp/neronet-start.log 2>&1 &"
echo "已提交启动，等待 40 秒后查看日志..."
sleep 40

echo
echo "=== 4. 启动日志 ==="
tail -40 /tmp/neronet-start.log 2>/dev/null

echo
echo "=== 5. 进程状态 ==="
ps -u qqbot -o pid,etime,cmd | grep -E "qq|neronet|node" | grep -v grep | head -15

echo
echo "=== 6. 监听端口 ==="
ss -lntp 2>/dev/null | grep -E ":5099|:5100|:3000|:3001" || echo "暂无 5099/3000/3001 监听"
