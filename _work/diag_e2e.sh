#!/usr/bin/env bash
set -uo pipefail
echo "=== 桥接日志（近 6 分钟，去掉刷屏）==="
journalctl -u qq-bridge --since "-6min" --no-pager 2>/dev/null | grep -vE "忽略未授权|sticker" | tail -25

echo
echo "=== hades-kb 是否被访问 ==="
journalctl -u hades-kb --since "-6min" --no-pager 2>/dev/null | tail -10

echo
echo "=== 会话状态 ==="
cat /root/qq-bridge/state/sessions.json 2>/dev/null

echo
echo "=== MCP 进程 ==="
pgrep -af hades_kb_mcp | cut -c1-100 || echo "  未启动"
