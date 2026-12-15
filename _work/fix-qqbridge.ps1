$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\fix-qqbridge.txt"
$lines = @()
function Say($s) { $script:lines += $s }

Say "=== BEFORE ==="
$t = Get-ScheduledTask -TaskName QqBridge -ErrorAction SilentlyContinue
Say ("  QqBridge state = " + $(if ($t) { $t.State } else { "missing" }))
$info = Get-ScheduledTaskInfo -TaskName QqBridge -ErrorAction SilentlyContinue
if ($info) { Say ("  LastRunTime=" + $info.LastRunTime + " LastTaskResult=" + $info.LastTaskResult) }
$lock = "C:\qq-bridge\state\bridge.lock"
if (Test-Path $lock) {
    $v = (Get-Content $lock -Raw -ErrorAction SilentlyContinue)
    if ($v) { $v = $v.Trim() }
    Say ("  lock = " + $v)
} else {
    Say "  lock = (none)"
}

Say ""
Say "=== STEP 1: stop task ==="
Stop-ScheduledTask -TaskName QqBridge -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

Say "=== STEP 2: kill bridge.js ==="
$procs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -and $_.Name -eq "node.exe" }
foreach ($p in $procs) {
    Say ("  kill " + $p.ProcessId)
    Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
}
Start-Sleep -Seconds 4

Say ""
Say "=== STEP 3: clear stale lock ==="
if (Test-Path $lock) {
    $lp = (Get-Content $lock -Raw -ErrorAction SilentlyContinue)
    if ($lp) { $lp = $lp.Trim() }
    $alive = $false
    if ($lp -match "^[0-9]+$") {
        $alive = [bool](Get-Process -Id ([int]$lp) -ErrorAction SilentlyContinue)
    }
    if ($alive) {
        Say ("  KEEP lock (pid " + $lp + " alive)")
    } else {
        Remove-Item $lock -Force -ErrorAction SilentlyContinue
        Say ("  removed lock (pid " + $lp + " gone)")
    }
} else {
    Say "  no lock"
}

Say ""
Say "=== STEP 4: start task ==="
Start-ScheduledTask -TaskName QqBridge
Start-Sleep -Seconds 22

Say ""
Say "=== AFTER ==="
$t2 = Get-ScheduledTask -TaskName QqBridge -ErrorAction SilentlyContinue
Say ("  QqBridge state = " + $(if ($t2) { $t2.State } else { "missing" }))
$info2 = Get-ScheduledTaskInfo -TaskName QqBridge -ErrorAction SilentlyContinue
if ($info2) { Say ("  LastTaskResult=" + $info2.LastTaskResult) }
$bp = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" -and $_.Name -eq "node.exe" }
foreach ($p in $bp) { Say ("  bridge pid = " + $p.ProcessId) }
$ns = netstat -ano | Select-String ":3001|:3100" | Select-String "LISTENING"
foreach ($n in $ns) { Say ("  " + $n.Line.Trim()) }
if (Test-Path $lock) {
    $v2 = (Get-Content $lock -Raw -ErrorAction SilentlyContinue)
    if ($v2) { $v2 = $v2.Trim() }
    Say ("  lock now = " + $v2)
}

Say ""
Say "=== bridge.out tail ==="
$tail = Get-Content "C:\qq-bridge\logs\bridge.out" -ErrorAction SilentlyContinue -Tail 10
foreach ($l in $tail) { Say ("  " + $l) }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "DONE"
