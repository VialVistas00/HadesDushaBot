#!/usr/bin/env bash
set -uo pipefail
echo "=== 系统信息 ==="
. /etc/os-release 2>/dev/null && echo "  $PRETTY_NAME  ($ID $VERSION_ID)"
uname -m

echo
echo "=== 网络出口（能否访问 tailscale 安装源）==="
for u in https://pkgs.tailscale.com https://github.com; do
  code=$(timeout 12 curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$u" 2>/dev/null || echo "000")
  echo "  $u -> $code"
done

echo
echo "=== 磁盘 / 内存 ==="
df -h / | tail -1
free -m | sed -n 2p

echo
echo "=== 是否已有 tailscaled 残留 ==="
ls /usr/sbin/tailscaled 2>/dev/null || echo "  无"
