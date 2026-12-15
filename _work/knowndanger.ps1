$ErrorActionPreference = "Continue"

Write-Output "=== tool-restrict.log 全文 ==="
Get-Content "C:\qq-bridge\state\tool-restrict.log" -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== qq-tool-restrict.mjs 的 KNOWN_DANGEROUS_GLOBAL_TOOLS ==="
$f = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
$lines = Get-Content $f -Encoding UTF8
$start = -1
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match "KNOWN_DANGEROUS_GLOBAL_TOOLS\s*=") { $start = $i; break }
}
if ($start -ge 0) {
    for ($i = $start; $i -lt [Math]::Min($start + 60, $lines.Count); $i++) {
        Write-Output ("  " + ($i + 1) + ": " + $lines[$i])
        if ($lines[$i] -match "^\s*\]") { break }
    }
}
