$ErrorActionPreference = "Continue"
$f = "C:\qq-bridge\src\bridge.js"
$lines = Get-Content $f -Encoding UTF8
Write-Output "=== L820-900 ==="
for ($i = 819; $i -lt [Math]::Min(901, $lines.Count); $i++) { Write-Output ("  " + ($i+1) + ": " + $lines[$i]) }
