$ErrorActionPreference = "Continue"
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$lines = Get-Content $patch -Encoding UTF8

Write-Output "=== L76-100 ==="
for ($i = 75; $i -lt [Math]::Min(100, $lines.Count); $i++) { Write-Output ("  " + ($i+1) + ": " + $lines[$i]) }

Write-Output ""
Write-Output "=== provider 名称（顶层键）==="
for ($i = 28; $i -lt [Math]::Min(120, $lines.Count); $i++) {
    if ($lines[$i] -match '^\s{6}([a-z0-9_-]+):\s*$') { Write-Output ("  provider: " + $matches[1]) }
}
