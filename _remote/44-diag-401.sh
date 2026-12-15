#!/usr/bin/env bash
# 步骤 44：诊断 DSH 401 —— 查鉴权方式
set -uo pipefail

echo "=== 1. DSH 启动日志（关键信息）==="
grep -iE "token|credential|cookie|auth|password" /tmp/dsh-web.log 2>/dev/null | head -20

echo
echo "=== 2. DSH 凭据文件 ==="
ls -la /root/.dsh/ 2>/dev/null | grep -iE "credential|secret|token"
cat /root/.dsh/.credentials.yaml 2>/dev/null | head -20 || echo "(无 .credentials.yaml)"

echo
echo "=== 3. 直接测 DSH API（带 token）==="
TOK=$(grep -oE 'token=[A-Za-z0-9_-]+' /tmp/dsh-web.log 2>/dev/null | head -1 | sed 's/token=//')
echo "token 前 12 位: ${TOK:0:12}..."
echo "--- 带 Bearer ---"
curl -s -o /dev/null -w "Bearer => %{http_code}\n" --max-time 10 http://127.0.0.1:3080/api/settings/describe -H "Authorization: Bearer $TOK"
echo "--- 带 Cookie ---"
curl -s -o /dev/null -w "Cookie => %{http_code}\n" --max-time 10 http://127.0.0.1:3080/api/settings/describe -H "Cookie: dsh_token=$TOK"
echo "--- 查询串 ---"
curl -s -o /dev/null -w "query => %{http_code}\n" --max-time 10 "http://127.0.0.1:3080/api/settings/describe?token=$TOK"

echo
echo "=== 4. bridge 如何取 token ==="
grep -n -E "credentials\.yaml|Authorization|Cookie|authToken" /home/qqbot/qq-bridge/src/dsh-client.js 2>/dev/null | head -20
