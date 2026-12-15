$ErrorActionPreference = "Continue"
Write-Output "=== 停止 NeroNet 任务 ==="
Stop-ScheduledTask -TaskName "NeroNet" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 3
Get-Process node -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue; Write-Output ("  killed node " + $_.Id) }
Start-Sleep -Seconds 3

Write-Output "=== 重启 ==="
Start-ScheduledTask -TaskName "NeroNet"
Write-Output "waiting 35s..."
Start-Sleep -Seconds 35

$tok = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
Write-Output "=== status ==="
Write-Output ("  " + (& curl.exe -s --max-time 8 "http://127.0.0.1:5100/status"))

Write-Output "=== group_list ==="
$r = & curl.exe -s --max-time 10 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_group_list" 2>&1
$j = $r | ConvertFrom-Json -ErrorAction SilentlyContinue
if ($j -and $j.status -eq "ok") {
    foreach ($g in $j.data) { Write-Output ("  " + $g.group_id + "  " + $g.group_name) }
} else { Write-Output ("  " + $r) }
