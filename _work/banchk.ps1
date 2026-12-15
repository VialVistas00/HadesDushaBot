$ErrorActionPreference = "Continue"
$tok = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"

Write-Output "=== 机器人自身信息 ==="
& curl.exe -s --max-time 10 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_group_member_info?group_id=433850751&user_id=3040423776" 2>&1 | Select-Object -First 2 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 重发测试（确认是否禁言）==="
$body = '{"group_id":433850751,"message":[{"type":"text","data":{"text":"[test]"}}]}'
$body | Set-Content "C:\Users\HPCT\t.json" -Encoding ASCII
& curl.exe -s --max-time 10 -H "Authorization: Bearer $tok" -H "Content-Type: application/json" -X POST "http://127.0.0.1:3000/send_group_msg" --data-binary "@C:\Users\HPCT\t.json" 2>&1 | Select-Object -First 2 | ForEach-Object { Write-Output ("  " + $_) }
