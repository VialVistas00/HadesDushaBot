#!/usr/bin/env bash
# 步骤 7b：实时从腾讯官方页面解析 Linux QQ amd64 deb 的真实下载地址
set -uo pipefail

echo "=== 抓取下载页 ==="
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
for page in \
  "https://im.qq.com/rainbow/linuxQQDownload" \
  "https://im.qq.com/linuxqq/download.html" \
  "https://im.qq.com/pcqq/" ; do
  html=$(curl -s -L --max-time 30 -H "User-Agent: $UA" "$page" 2>/dev/null || true)
  n=${#html}
  echo "--- $page  (len=$n) ---"
  if [ "$n" -gt 100 ]; then
    printf '%s' "$html" | grep -oE 'https?://[^"'"'"' <>]+\.deb' | sort -u | head -20
  fi
done

echo
echo "=== 试探常见最新版本路径 ==="
for v in 3.2.20 3.2.19 3.2.18 3.2.17 3.2.16 3.2.15 ; do
  for d in 250626 250101 241225 ; do
    u="https://dldir1v6.qq.com/qqfile/qq/QQNT/Linux/QQ_${v}_${d}_amd64_01.deb"
    c=$(curl -s -o /dev/null -w '%{http_code}' -I --max-time 10 "$u")
    [ "$c" = "200" ] && echo "FOUND $u"
  done
done
echo "探测结束"
