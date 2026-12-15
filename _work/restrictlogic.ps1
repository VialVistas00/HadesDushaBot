$ErrorActionPreference = "Continue"

$f = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
$lines = Get-Content $f -Encoding UTF8

Write-Output "=== SAFE_PREFIXES 完整定义（L218-240）==="
for ($i = 217; $i -lt [Math]::Min(242, $lines.Count); $i++) {
    Write-Output ("  " + ($i + 1) + ": " + $lines[$i])
}

Write-Output ""
Write-Output "=== 过滤逻辑（L390-420）==="
for ($i = 389; $i -lt [Math]::Min(422, $lines.Count); $i++) {
    Write-Output ("  " + ($i + 1) + ": " + $lines[$i])
}
