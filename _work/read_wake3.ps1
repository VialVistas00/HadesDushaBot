$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\wake3.txt"
$lines = @()

$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8

$lines += "=== buildWakePromptV2 (L11196-11320) ==="
for ($i = 11195; $i -lt [Math]::Min(11320, $all.Count); $i++) {
    $lines += ("  " + ($i+1) + ": " + $all[$i])
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
