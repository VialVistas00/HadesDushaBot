#!/usr/bin/env bash
# 步骤 55：等 NeroNet 接入 + 恢复 bridge
set -uo pipefail

echo "=== 1. 等待 NeroNet 接入（最多 90s）==="
for i in $(seq 1 15); do
  st=$(curl -s --max-time 5 http://127.0.0.1:5100/status 2>/dev/null)
  if echo "$st" | grep -q '"ready":true'; then
    echo "已就绪（$((i*6))s）:"
    echo "$st"
    break
  fi
  sleep 6
done

echo
echo "=== 2. OneBot 验证 ==="
TOKEN=$(grep -oE '"accessToken" *: *"[^"]*"' /home/qqbot/NeroNet/data/config/onebot_3040423776.json | head -1 | sed 's/.*: *"//;s/"//')
curl -s --max-time 10 -X POST http://127.0.0.1:3000/get_login_info -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}'

echo
echo
echo "=== 3. systemd 服务全状态 ==="
for s in xvfb-qq neronet dsh-web qq-bridge; do
  printf "%-12s %s\n" "$s" "$(systemctl is-active $s 2>/dev/null)"
done

echo
echo "=== 4. 端口 ==="
ss -lntp 2>/dev/null | grep -E ":3000|:3001|:3080|:3100" | head -6
