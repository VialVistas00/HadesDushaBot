$ErrorActionPreference = "Continue"

$f = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
$lines = Get-Content $f -Encoding UTF8

Write-Output "=== L330-395（隐藏逻辑）==="
for ($i = 329; $i -lt [Math]::Min(396, $lines.Count); $i++) {
    Write-Output ("  " + ($i + 1) + ": " + $lines[$i])
}
