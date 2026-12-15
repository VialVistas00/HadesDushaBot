$ErrorActionPreference = "Continue"
$taskName = "HadesKB"

Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

$py = "C:\Users\HPCT\tools\python\python.exe"
$script = "D:\hades-kb\hades_kb_server.py"
$args = "-u `"$script`" --host 0.0.0.0 --port 8137 --token vmdev"

$action = New-ScheduledTaskAction -Execute $py -Argument $args -WorkingDirectory "D:\hades-kb"
$trigger = New-ScheduledTaskTrigger -AtLogOn
$trigger2 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration ([TimeSpan]::FromDays(3650))
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType S4U -RunLevel Highest

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($trigger,$trigger2) -Settings $settings -Principal $principal -Force | Out-Null
Write-Output "task_registered"

Start-ScheduledTask -TaskName $taskName
Write-Output "task_started"

for ($i = 1; $i -le 30; $i++) {
    Start-Sleep -Seconds 1
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:8137/health" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) { Write-Output ("up_in=" + $i + "s"); break }
    } catch { }
}

Get-ScheduledTask -TaskName $taskName | ForEach-Object { Write-Output ("state=" + $_.State) }
try {
    $h2 = Invoke-WebRequest -Uri "http://127.0.0.1:8137/health" -UseBasicParsing -TimeoutSec 5
    Write-Output ("HEALTH=" + $h2.Content)
} catch { Write-Output ("FAIL=" + $_.Exception.Message) }
Get-NetTCPConnection -LocalPort 8137 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("LISTEN " + $_.LocalAddress) }
