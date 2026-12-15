$ErrorActionPreference = "Continue"
$taskName = "NeroNet"
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

$action = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument '-NoProfile -ExecutionPolicy Bypass -File "C:\NeroNet\scripts\Start-NeroNet.ps1"' `
    -WorkingDirectory "C:\NeroNet"
$trigger1 = New-ScheduledTaskTrigger -AtLogOn -User "DESKTOP-H224ML6\HPCT"
$trigger2 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(3) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration ([TimeSpan]::FromDays(3650))
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -Hidden
$principal = New-ScheduledTaskPrincipal -UserId "DESKTOP-H224ML6\HPCT" -LogonType Interactive -RunLevel Highest

$r = Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($trigger1,$trigger2) -Settings $settings -Principal $principal -Force -ErrorAction SilentlyContinue
if ($r) { Write-Output "REGISTERED" } else { Write-Output "REGISTER_FAILED" }

Start-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
Write-Output "started, waiting 30s..."
Start-Sleep -Seconds 30

Write-Output "--- node 进程 ---"
Get-Process node -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  pid=" + $_.Id) }
Write-Output "--- 端口 ---"
foreach ($port in @(5099,5100,3000,3001)) {
    $c = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { Write-Output ("  " + $port + " LISTEN") } else { Write-Output ("  " + $port + " -") }
}
Write-Output "--- status ---"
$st = & curl.exe -s --max-time 8 "http://127.0.0.1:5100/status" 2>&1
Write-Output ("  " + $st)
