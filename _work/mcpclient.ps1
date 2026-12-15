$ErrorActionPreference = "Continue"

Write-Output "=== mcp-client 包是否存在 ==="
$base = "C:\Users\HPCT\.dsh\profiles\node_modules\@deepseek-ai"
if (Test-Path $base) {
    $found = Get-ChildItem $base -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*mcp*" }
    foreach ($f in $found) { Write-Output ("  " + $f.Name) }
    Write-Output ("  dsh-mcp-client exists=" + (Test-Path (Join-Path $base "dsh-mcp-client")))
} else {
    Write-Output "  profiles/node_modules 不存在"
}

Write-Output ""
Write-Output "=== DSH 安装目录里的 mcp-client ==="
$app = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\app.asar.unpacked\dsh\node_modules\@deepseek-ai"
if (Test-Path $app) {
    Get-ChildItem $app -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*mcp*" } | ForEach-Object { Write-Output ("  " + $_.Name) }
}

Write-Output ""
Write-Output "=== dshweb.out 是否有 mcp 报错 ==="
$log = Get-Content "C:\qq-bridge\logs\dshweb.out" -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
if ($log.Length -gt 0) {
    Write-Output ("  log_len=" + $log.Length)
    ($log -split "`n") | Where-Object { $_ -match "mcp|MCP|error|Error" } | Select-Object -First 15 | ForEach-Object { Write-Output ("  " + $_) }
} else { Write-Output "  日志为空" }
