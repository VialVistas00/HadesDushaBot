#!/usr/bin/env bash
# 步骤 51：精确定位并杀掉占用 5100 的孤儿进程
set -uo pipefail

echo "=== 1. 谁占着 5100/5099/3000/3001 ==="
ss -lntp 2>/dev/null | grep -E ":5100|:5099|:3000|:3001"

echo
echo "=== 2. 列出所有相关进程（含完整命令行）==="
ps -eo pid,ppid,user,etime,cmd | grep -E "neronet|index.mjs|/opt/QQ" | grep -v grep | head -15

echo
echo "=== 3. 强杀 5100 占用者 ==="
for port in 5100 5099 3000 3001; do
  pids=$(ss -lntp 2>/dev/null | grep ":$port " | grep -oE 'pid=[0-9]+' | cut -d= -f2 | sort -u)
  for p in $pids; do
    echo "kill -9 $p (port $port)"
    kill -9 "$p" 2>/dev/null || true
  done
done
sleep 4

echo
echo "=== 4. 复查 ==="
ss -lntp 2>/dev/null | grep -E ":5100|:5099|:3000|:3001" || echo "端口全部释放"
ps -eo pid,user,cmd | grep -E "neronet|index.mjs" | grep -v grep | head -5 || echo "无 NeroNet 进程"

echo
echo "=== 5. supervisor 错误日志（真实原因）==="
ls -lt /home/qqbot/NeroNet/data/supervisor*.log 2>/dev/null | head -3
for f in $(ls -t /home/qqbot/NeroNet/data/supervisor*.log 2>/dev/null | head -1); do
  echo "--- $f ---"
  tail -25 "$f"
done
