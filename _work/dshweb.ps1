$ErrorActionPreference = "Continue"
$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"
$logDir = "C:\qq-bridge\logs"
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Force -Path $logDir | Out-Null }

$taskName = "DshWeb"
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

# 用 cmd 包一层，把 stdout 落盘（dsh web 会打印带 token 的 URL）
$inner = "`"$cli`" web --port 3080 --host 127.0.0.1 --no-open > `"$logDir\dshweb.out`" 2>`"$logDir\dshweb.err`""
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c $inner" -WorkingDirectory "C:\qq-bridge"
$trigger = New-ScheduledTaskTrigger -AtLogOn -User "DESKTOP-H224ML6\HPCT"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -Hidden
$principal = New-ScheduledTaskPrincipal -UserId "DESKTOP-H224ML6\HPCT" -LogonType Interactive -RunLevel Highest

$r = Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force -ErrorAction SilentlyContinue
if ($r) { Write-Output "REGISTERED" } else { Write-Output "FAILED" }

Start-ScheduledTask -TaskName $taskName
Write-Output "waiting 40s..."
Start-Sleep -Seconds 40

Write-Output ""
Write-Output "=== 端口 3080 ==="
& netstat -ano | Select-String ":3080" | Select-Object -First 3 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== stdout ==="
Get-Content "$logDir\dshweb.out" -ErrorAction SilentlyContinue | Select-Object -First 15 | ForEach-Object { Write-Output ("  " + $_) }
Write-Output "=== stderr ==="
Get-Content "$logDir\dshweb.err" -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_) }
