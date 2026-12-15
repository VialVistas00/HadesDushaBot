$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\modes.txt"
$lines = @()
$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8

$lines += "=== L80-130（模式说明）==="
for ($i = 79; $i -lt [Math]::Min(131, $all.Count); $i++) { $lines += ("  " + ($i+1) + ": " + $all[$i]) }

$lines += ""
$lines += "=== 哪里决定 currentMode ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "currentMode\s*=|resolveMode|mode\s*===\s*'chat'") {
        $lines += ("  L" + ($i+1) + ": " + $all[$i].Trim())
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
