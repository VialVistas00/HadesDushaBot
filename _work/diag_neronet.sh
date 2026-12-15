#!/usr/bin/env bash
set -uo pipefail
echo "=== 1. NeoNet 配置文件 mtime（看是否被我改过）==="
ls -la --time-style=full-iso /home/qqbot/NeroNet/data/config/*.json 2>/dev/null

echo
echo "=== 2. 完整 onebot 配置 ==="
cat /home/qqbot/NeroNet/data/config/onebot_3040423776.json

echo
echo "=== 3. NeoNet 启动日志（近期）==="
journalctl -u neronet --since "-20min" --no-pager 2>/dev/null | tail -20

echo
echo "=== 4. NeoNet supervisor 日志 ==="
ls -t /home/qqbot/NeroNet/data/supervisor-*.log 2>/dev/null | head -1 | xargs -r tail -25 | cut -c1-160
