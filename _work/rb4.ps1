$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\rb4.txt"
$lines = @()

$src = "C:\qq-bridge\src\bridge.js"
$good = "C:\qq-bridge\src\bridge.js.bak-atonly-2026-11-26T10-45-01"

$lines += "=== 检查候选备份语法 ==="
$chk = & "C:\Program Files\nodejs\node.exe" --check $good 2>&1
$lines += ("  backup syntax exit=" + $LASTEXITCODE)
if ($chk) { $lines += ("  " + ($chk -join ' ')) }

# 恢复
Copy-Item $good $src -Force
$lines += "RESTORED"

$chk2 = & "C:\Program Files\nodejs\node.exe" --check $src 2>&1
$lines += ("  current syntax exit=" + $LASTEXITCODE)
if ($chk2) { $lines += ("  " + ($chk2 -join ' ')) }

$lines += ""
$lines += "=== 确认 ATONLY-FIX 标记 ==="
Select-String -Path $src -Pattern "ATONLY-FIX" | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
