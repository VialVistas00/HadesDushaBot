$ErrorActionPreference = "Continue"
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$lines = Get-Content $patch -Encoding UTF8
Write-Output "=== L24-75 (llm 配置) ==="
for ($i = 23; $i -lt [Math]::Min(75, $lines.Count); $i++) {
    Write-Output ("  " + ($i+1) + ": " + $lines[$i])
}
