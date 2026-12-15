$ErrorActionPreference = "Continue"

$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$lines = Get-Content $patch -Encoding UTF8

# 找到 qq-tool-restrict 那一行，在其后插入 disabled: true（保持相同缩进）
$out = New-Object System.Collections.Generic.List[string]
$done = $false
foreach ($line in $lines) {
    $out.Add($line)
    if (-not $done -and $line -match '^(\s*)-\s*id:\s*qq-tool-restrict\s*$') {
        $indent = $matches[1] + "  "
        $out.Add($indent + "disabled: true")
        $done = $true
    }
}

if ($done) {
    Set-Content -Path $patch -Value $out -Encoding UTF8
    Write-Output "DISABLED_OK"
} else {
    Write-Output "NOT_FOUND"
}

Select-String -Path $patch -Pattern "qq-tool-restrict" -Context 0,2 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
