$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\restart-hades.txt"
$lines = @()

function Say($s) { $script:lines += $s }

Say "=== STEP 0: before ==="
foreach ($t in @("HadesKB", "NeroNet", "DshWeb", "QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    Say ("  " + $t + " = " + $(if ($x) { $x.State } else { "missing" }))
}

Say ""
Say "=== STEP 1: stop tasks ==="
foreach ($t in @("QqBridge", "DshWeb", "HadesKB")) {
    Stop-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    Say ("  stopped " + $t)
}
Start-Sleep -Seconds 3

Say ""
Say "=== STEP 2: kill processes ==="
$procs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object {
        $_.CommandLine -like "*bridge.js*" -or
        $_.CommandLine -like "*cli.js*web*" -or
        $_.CommandLine -like "*mcp-onebot*" -or
        $_.CommandLine -like "*hades_kb_mcp*" -or
        $_.CommandLine -like "*hades_kb_server*"
    }
foreach ($p in $procs) {
    Say ("  kill " + $p.ProcessId + " " + $p.Name)
    Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
}
Start-Sleep -Seconds 4

Say ""
Say "=== STEP 3: start HadesKB ==="
Start-ScheduledTask -TaskName "HadesKB"
Start-Sleep -Seconds 8
$h = Get-ScheduledTask -TaskName "HadesKB" -ErrorAction SilentlyContinue
Say ("  HadesKB = " + $(if ($h) { $h.State } else { "missing" }))

Say ""
Say "=== STEP 4: start DshWeb and capture token ==="
Remove-Item "C:\qq-bridge\logs\dshweb.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "DshWeb"
Start-Sleep -Seconds 42
$tl = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue | Select-String "token="
if ($tl) {
    $first = @($tl)[0].Line
    $m = [regex]::Match($first, "token=(\S+)")
    if ($m.Success) {
        $tok = $m.Groups[1].Value
        $cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8
        $old = ""
        $om = [regex]::Match($cfg, '"authToken":\s*"([^"]*)"')
        if ($om.Success) { $old = $om.Groups[1].Value }
        $cfg2 = $cfg -replace '"authToken":\s*"[^"]*"', ('"authToken": "' + $tok + '"')
        [System.IO.File]::WriteAllText("C:\qq-bridge\config.json", $cfg2, [System.Text.UTF8Encoding]::new($false))
        Say ("  TOKEN_OK len=" + $tok.Length + " changed=" + ($old -ne $tok))
    } else {
        Say "  TOKEN_REGEX_FAIL"
    }
} else {
    Say "  TOKEN_NOT_FOUND in dshweb.out"
    $tail = Get-Content "C:\qq-bridge\logs\dshweb.out" -ErrorAction SilentlyContinue -Tail 12
    foreach ($l in $tail) { Say ("    | " + $l) }
}

Say ""
Say "=== STEP 5: start QqBridge ==="
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 38

Say ""
Say "=== STEP 6: final state ==="
$allOk = $true
foreach ($t in @("HadesKB", "NeroNet", "DshWeb", "QqBridge")) {
    $x = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    $st = $(if ($x) { $x.State } else { "missing" })
    Say ("  " + $t + " = " + $st)
    if ($t -ne "NeroNet" -and $st -ne "Running") { $allOk = $false }
}
Say ("  ALL_RUNNING=" + $allOk)

Say ""
Say "=== STEP 7: processes ==="
$now = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object {
        $_.CommandLine -like "*bridge.js*" -or
        $_.CommandLine -like "*cli.js*web*" -or
        $_.CommandLine -like "*mcp-onebot*" -or
        $_.CommandLine -like "*hades_kb*"
    }
foreach ($p in $now) { Say ("  " + $p.ProcessId + " " + $p.Name) }

Say ""
Say "=== STEP 8: KB lookup sanity (fresh process) ==="
$py = @'
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\hades-kb\tools")
import recipe_lookup as R
for q in ["dun2", "dun3"]:
    pass
r1 = R.lookup("\u76fe2")
r2 = R.lookup("\u76fe3")
print("shield2:", (r1 or {}).get("id"), "|", (r1 or {}).get("title"))
print("shield3:", (r2 or {}).get("id"), "|", (r2 or {}).get("title"))
print("s2_has_unlock:", "\u3010\u89e3\u9501\u65b9\u5f0f" in ((r1 or {}).get("answer") or ""))
print("s3_has_unlock:", "\u3010\u89e3\u9501\u65b9\u5f0f" in ((r2 or {}).get("answer") or ""))
'@
$py | Set-Content "C:\Users\HPCT\kbchk.py" -Encoding UTF8
$kbr = (& "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\kbchk.py" 2>&1) -join "`n"
foreach ($l in ($kbr -split "`n")) { Say ("  " + $l) }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "DONE"
