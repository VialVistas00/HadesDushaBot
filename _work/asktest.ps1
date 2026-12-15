$ErrorActionPreference = "Continue"
$tok = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"

# 发一条 @ 提问
$body = '{"group_id":433850751,"message":[{"type":"at","data":{"qq":"3040423776"}},{"type":"text","data":{"text":" 关羽形态怎么解锁？"}}]}'
$body | Set-Content "C:\Users\HPCT\q.json" -Encoding UTF8

Write-Output "=== 发送提问 ==="
$r = & curl.exe -s --max-time 15 -H "Authorization: Bearer $tok" -H "Content-Type: application/json" -X POST "http://127.0.0.1:3000/send_group_msg" --data-binary "@C:\Users\HPCT\q.json" 2>&1
Write-Output ("  " + $r)

Write-Output ""
Write-Output "=== 等待 100s ==="
Start-Sleep -Seconds 100

Write-Output "=== bridge 日志（最近）==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 20 | ForEach-Object { Write-Output ("  " + $_) }
