$ErrorActionPreference = "Continue"
Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Write-Output "waiting 40s..."
Start-Sleep -Seconds 40

Write-Output "=== bridge 日志（前 25 行）==="
$log = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
$log | Select-Object -First 25 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 进程 ==="
Get-CimInstance Win32_Process -Filter "Name='node.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" } |
    ForEach-Object { Write-Output ("  bridge pid=" + $_.ProcessId) }
