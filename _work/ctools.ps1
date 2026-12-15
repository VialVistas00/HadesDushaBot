$ErrorActionPreference = "Continue"
$tok = "TYNAAFbdacOpagejrMaa77tG58Izzm0ulRn6BanDYRQ"

Write-Output "=== 用控制台接口查会话工具面 ==="
# qq-bridge 控制台在 3100
$consoleToken = Get-Content "C:\qq-bridge\state\console-token" -Raw -ErrorAction SilentlyContinue
Write-Output ("  consoleToken=" + $consoleToken)

# 试 /api/tools
$r = & curl.exe -s --max-time 8 -H "X-Console-Token: $consoleToken" "http://127.0.0.1:3100/api/tools" 2>&1
Write-Output ("  " + $r.Substring(0,[Math]::Min(300,$r.Length)))

Write-Output ""
Write-Output "=== 试 /api/status ==="
$r2 = & curl.exe -s --max-time 8 -H "X-Console-Token: $consoleToken" "http://127.0.0.1:3100/api/status" 2>&1
Write-Output ("  " + $r2.Substring(0,[Math]::Min(400,$r2.Length)))
