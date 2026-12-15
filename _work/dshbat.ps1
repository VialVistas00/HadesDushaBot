$ErrorActionPreference = "Continue"
$bat = "C:\qq-bridge\start-dshweb.bat"
$content = @"
@echo off
cd /d C:\qq-bridge
"C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd" web --port 3080 --host 127.0.0.1 --no-open > C:\qq-bridge\logs\dshweb.out 2>&1
"@
Set-Content -Path $bat -Value $content -Encoding ASCII
Write-Output "bat written"
Get-Content $bat | ForEach-Object { Write-Output ("  " + $_) }

# 更新计划任务指向 bat
$taskName = "DshWeb"
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
$action = New-ScheduledTaskAction -Execute $bat -WorkingDirectory "C:\qq-bridge"
$trigger = New-ScheduledTaskTrigger -AtLogOn -User "DESKTOP-H224ML6\HPCT"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -Hidden
$principal = New-ScheduledTaskPrincipal -UserId "DESKTOP-H224ML6\HPCT" -LogonType Interactive -RunLevel Highest
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
Write-Output "task updated"

Start-ScheduledTask -TaskName $taskName
Write-Output "waiting 45s..."
Start-Sleep -Seconds 45

& netstat -ano | Select-String ":3080" | Select-Object -First 2 | ForEach-Object { Write-Output ("  PORT " + $_.Line.Trim()) }
Write-Output "--- out ---"
Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-Object -First 12 | ForEach-Object { Write-Output ("  " + $_) }
