$ErrorActionPreference = "Continue"
$bridge = "C:\qq-bridge\src\bridge.js"
$lines = Get-Content $bridge -Encoding UTF8
Write-Output "=== L11750-11770 ==="
for ($i = 11749; $i -lt [Math]::Min(11772, $lines.Count); $i++) { Write-Output ("  " + ($i+1) + ": " + $lines[$i]) }
