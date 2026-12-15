#!/usr/bin/env bash
set -uo pipefail
TOK=6aWov6PNsvIRehB4vsxvDUpNoKnpJPmM5OQrGmCsxYw

echo "=== 1. QQ 登录状态 ==="
curl -s --max-time 15 -H "Authorization: Bearer $TOK" "http://127.0.0.1:3000/get_login_info"
echo
echo
echo "=== 2. NeoNet 就绪状态 ==="
curl -s --max-time 15 "http://127.0.0.1:5100/status"
echo
echo
echo "=== 3. QQ 进程是否还在 ==="
pgrep -af "/opt/QQ/qq" | head -3 | cut -c1-100
echo
echo "=== 4. NeoNet 进程 ==="
pgrep -af "NeroNet" | head -3 | cut -c1-100
echo
echo "=== 5. ws 3001 连接数（桥接是否连着）==="
ss -tn 2>/dev/null | grep 3001 | head -5
echo
echo "=== 6. 最近 20 条 QQ 输出日志里的错误 ==="
tail -200 /home/qqbot/NeroNet/data/qq-output.log 2>/dev/null | grep -iE "error|disconnect|offline|kick|fail" | tail -8 | cut -c1-140
