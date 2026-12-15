$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\lock.txt"
$lines = @()

$p = "C:\qq-bridge\src\bridge.js"
$c = Get-Content $p -Encoding UTF8
$lines += "=== pickWakeTriggersV2 附近 ==="
$i = 0
$found = $false
foreach ($l in $c) {
    $i++
    if ($l -match "pickWakeTriggersV2") { $found = $true; $start = $i }
    if ($found -and $i -ge $start -and $i -le ($start + 60)) {
        $lines += ("  L" + $i + ": " + $l.TrimEnd())
    }
    if ($found -and $i -gt ($start + 60)) { break }
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
