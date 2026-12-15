#!/usr/bin/env bash
# 步骤 3：列出 NapCat 可用 Release 资源
set -uo pipefail

TAGS="v4.9.0 v4.8.100 v4.8.90 v4.8.80 v4.8.50 v4.8.20 v4.8.0 v4.7.50 v4.7.0 v4.6.70 v4.6.0"

for t in $TAGS; do
  # 检查 release 页面是否存在
  code=$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 20 "https://github.com/NapNeko/NapCatQQ/releases/tag/$t")
  echo "TAG $t => $code"
done
