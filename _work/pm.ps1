$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\presetmode.txt"
$lines = @()
$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8

$lines += "=== modePreset 函数 ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "function modePreset") {
        for ($j = $i; $j -lt [Math]::Min($i + 30, $all.Count); $j++) { $lines += ("  " + ($j+1) + ": " + $all[$j]) }
        break
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
