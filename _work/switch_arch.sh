#!/usr/bin/env bash
set -uo pipefail

echo "=== 1. 停止并禁用阿里云上的 hades-kb（改由本机提供）==="
systemctl stop hades-kb.service 2>/dev/null || true
systemctl disable hades-kb.service 2>/dev/null || true
echo "  hades-kb: active=$(systemctl is-active hades-kb 2>/dev/null) enabled=$(systemctl is-enabled hades-kb 2>/dev/null)"

echo
echo "=== 2. 释放内存（hades-kb 停掉后）==="
free -m | sed -n '1,2p'

echo
echo "=== 3. 确认 8137 已释放 ==="
ss -tln 2>/dev/null | grep 8137 || echo "  已释放"

echo
echo "=== 4. 剩余服务 ==="
for s in dsh-web qq-bridge neronet; do
  printf "  %-12s %s\n" "$s" "$(systemctl is-active $s 2>/dev/null)"
done
