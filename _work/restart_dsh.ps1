$ErrorActionPreference = "Continue"
Write-Output "=== 停止 DshWeb ==="
Stop-ScheduledTask -TaskName "DshWeb" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 3
Get-CimInstance Win32_Process -Filter "Name='DeepSeek Harness.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*web*--port*3080*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("  killed " + $_.ProcessId) }
Start-Sleep -Seconds 2

# 清空日志
Remove-Item "C:\qq-bridge\logs\dshweb.out" -Force -ErrorAction SilentlyContinue

Write-Output "=== 启动 ==="
Start-ScheduledTask -TaskName "DshWeb"
Write-Output "waiting 50s..."
Start-Sleep -Seconds 50

Write-Output "=== 端口 ==="
& netstat -ano | Select-String ":3080" | Select-Object -First 2 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== 启动日志 ==="
Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_) }
