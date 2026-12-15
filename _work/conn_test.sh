#!/usr/bin/env bash
echo "=== 从阿里云测试访问本机知识库 ==="
echo "  本机 LAN IP: 10.60.238.235:8137"
echo
echo -n "  curl 测试: "
timeout 12 curl -s --max-time 10 -o /dev/null -w "HTTP %{http_code}, %{time_total}s" \
  http://10.60.238.235:8137/health 2>&1 || echo "连接失败（预期：私网地址不可达）"
echo
echo
echo "=== 阿里云自有网络信息 ==="
echo -n "  公网 IP: "
timeout 8 curl -s --max-time 6 https://api.ipify.org 2>/dev/null || echo "(取不到)"
echo
echo -n "  内网 IP: "
hostname -I 2>/dev/null | awk '{print $1}'
echo
echo "=== 是否有 tailscale ==="
which tailscale 2>/dev/null && tailscale status 2>&1 | head -3 || echo "  未安装"
echo
echo "=== 是否有 frp / ngrok / wg ==="
for c in frpc ngrok wg wg-quick; do
  which $c >/dev/null 2>&1 && echo "  有: $c" || true
done
