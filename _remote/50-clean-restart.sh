#!/usr/bin/env bash
# 步骤 50：彻底清理（含残留 QQ/端口占用）后重启 NeroNet
set -uo pipefail

echo "=== 1. 停服务 ==="
systemctl stop neronet 2>/dev/null || true
systemctl stop xvfb-qq 2>/dev/null || true
sleep 2

echo "=== 2. 杀掉所有残留 ==="
pkill -9 -f "neronet/app/index.mjs" 2>/dev/null || true
pkill -9 -u qqbot -f "/opt/QQ/qq" 2>/dev/null || true
pkill -9 -f "Xvfb :99" 2>/dev/null || true
sleep 4

echo "=== 3. 检查残留 ==="
pgrep -af "neronet|/opt/QQ/qq|Xvfb :99" | head -5 || echo "已清空"
echo "--- 端口 ---"
ss -lntp 2>/dev/null | grep -E ":5100|:5099|:3000|:3001" || echo "相关端口已释放"

echo
echo "=== 4. 清理状态文件 ==="
rm -f /home/qqbot/NeroNet/data/STOP /home/qqbot/NeroNet/data/RETRY /home/qqbot/NeroNet/data/active-supervisor.json 2>/dev/null
rm -f /tmp/.X99-lock /tmp/.X11-unix/X99 2>/dev/null
echo done

echo
echo "=== 5. 启动 Xvfb ==="
systemctl start xvfb-qq
sleep 3
pgrep -af "Xvfb :99" | head -2

echo
echo "=== 6. 启动 NeroNet ==="
systemctl start neronet
for i in $(seq 1 25); do
  sleep 6
  st=$(curl -s --max-time 5 http://127.0.0.1:5100/status 2>/dev/null)
  if echo "$st" | grep -q '"ready"'; then
    echo "状态（$((i*6))s）: $(echo "$st" | head -c 200)"
    break
  fi
done

echo
echo "=== 7. 最终状态 ==="
systemctl --no-pager --lines=0 status neronet 2>&1 | grep -E "●|Active:"
ss -lntp 2>/dev/null | grep -E ":3000|:3001|:5100" | head -4
echo "--- supervisor 日志尾 ---"
tail -8 /home/qqbot/NeroNet/data/supervisor.service.log 2>/dev/null
tail -5 /home/qqbot/NeroNet/data/supervisor.service.err.log 2>/dev/null
