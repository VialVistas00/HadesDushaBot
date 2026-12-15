$ErrorActionPreference = "Continue"

$dump = Get-Content "C:\Users\HPCT\dumpcfg.txt" -Raw -Encoding UTF8

Write-Output "=== dump 里所有 plugin id（含 mcp）==="
($dump -split "`n") | Select-String -Pattern "^\s*- id:\s+(\S+)" |
    ForEach-Object { $_.Line.Trim() } | Sort-Object -Unique |
    Where-Object { $_ -match "mcp|tool|preset" } | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== preset hades-qa 的 plugins 列表 ==="
$idx = $dump.IndexOf("preset-hades-qa")
if ($idx -ge 0) {
    $seg = $dump.Substring($idx, [Math]::Min(6000, $dump.Length - $idx))
    ($seg -split "`n") | Select-String -Pattern "^\s+- id:" | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
}

Write-Output ""
Write-Output "=== mcp-client 包是否存在 ==="
$p = "C:\Users\HPCT\.dsh\profiles\node_modules\@deepseek-ai\dsh-mcp-client"
Write-Output ("  exists=" + (Test-Path $p))
if (Test-Path $p) { Get-ChildItem $p | ForEach-Object { Write-Output ("    " + $_.Name) } }
