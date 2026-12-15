$ErrorActionPreference = "Continue"
Stop-ScheduledTask -TaskName "QqBridge" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-CimInstance Win32_Process -Filter "Name='node.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 3
Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Write-Output "bridge restarted, waiting 25s"
Start-Sleep -Seconds 25

Write-Output "=== 发送提问 ==="
& "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\send_q.py" 2>&1 | Select-Object -First 3
