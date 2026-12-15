$ErrorActionPreference = "Continue"
$taskName = "HadesKB"
Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue

$py = "C:\Users\HPCT\tools\python\python.exe"
$args = '-u "D:\hades-kb\hades_kb_server.py" --host 0.0.0.0 --port 8137 --token vmdev'

$action = New-ScheduledTaskAction -Execute $py -Argument $args -WorkingDirectory "D:\hades-kb"
$trigger1 = New-ScheduledTaskTrigger -AtLogOn -User "DESKTOP-H224ML6\HPCT"
$trigger2 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration ([TimeSpan]::FromDays(3650))
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -Hidden
$principal = New-ScheduledTaskPrincipal -UserId "DESKTOP-H224ML6\HPCT" -LogonType Interactive -RunLevel Highest

$r = Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($trigger1,$trigger2) -Settings $settings -Principal $principal -Force -ErrorAction SilentlyContinue
if ($r) { Write-Output "REGISTERED" } else { Write-Output "REGISTER_FAILED" }

Start-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
for ($i = 1; $i -le 25; $i++) {
    Start-Sleep -Seconds 1
    try {
        $resp = Invoke-WebRequest -Uri "http://127.0.0.1:8137/health" -UseBasicParsing -TimeoutSec 2
        if ($resp.StatusCode -eq 200) { Write-Output ("UP_IN=" + $i); break }
    } catch { }
}
try {
    $h = Invoke-WebRequest -Uri "http://127.0.0.1:8137/health" -UseBasicParsing -TimeoutSec 5
    Write-Output ("HEALTH=" + $h.Content)
} catch { Write-Output ("STILL_DOWN") }
$t = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($t) { Write-Output ("STATE=" + $t.State); (Get-ScheduledTaskInfo -TaskName $taskName).LastTaskResult | ForEach-Object { Write-Output ("LASTRESULT=" + $_) } }
