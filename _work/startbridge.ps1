$ErrorActionPreference = "Continue"

# 创建 workspace
New-Item -ItemType Directory -Force -Path "C:\qq-bridge\workspace" | Out-Null
New-Item -ItemType Directory -Force -Path "C:\qq-bridge\state" | Out-Null

$bat = "C:\qq-bridge\start-bridge.bat"
$content = @"
@echo off
cd /d C:\qq-bridge
set NODE_PATH=C:\qq-bridge\node_modules
"C:\Program Files\nodejs\node.exe" src\bridge.js > C:\qq-bridge\logs\bridge.out 2>&1
"@
Set-Content -Path $bat -Value $content -Encoding ASCII
Write-Output "bat_written"

$taskName = "QqBridge"
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
$action = New-ScheduledTaskAction -Execute $bat -WorkingDirectory "C:\qq-bridge"
$trigger = New-ScheduledTaskTrigger -AtLogOn -User "DESKTOP-H224ML6\HPCT"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -Hidden
$principal = New-ScheduledTaskPrincipal -UserId "DESKTOP-H224ML6\HPCT" -LogonType Interactive -RunLevel Highest
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
Write-Output "task_registered"

Start-ScheduledTask -TaskName $taskName
Write-Output "waiting 40s..."
Start-Sleep -Seconds 40

Write-Output ""
Write-Output "=== bridge 日志 ==="
Get-Content "C:\qq-bridge\logs\bridge.out" -ErrorAction SilentlyContinue | Select-Object -First 30 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 进程 ==="
Get-Process node -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  node pid=" + $_.Id) }
