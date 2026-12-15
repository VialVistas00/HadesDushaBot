#!/usr/bin/env bash
# 查看唤醒触发器的判定逻辑与群/私聊分流
set -uo pipefail
cd /root/qq-bridge/src

echo "=== 1. detectTrigger 附近（10900-10960）==="
sed -n '10900,10960p' bridge.js

echo
echo "=== 2. 私聊如何处理（是否走 group 触发器）==="
grep -n -E "isPrivate|private:|'private'|kind === 'private'" bridge.js | sed -n '1,25p'
