$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\v2.txt"
$lines = @()
$lines += (& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\fix_v2.js" 2>&1)
$lines += "=== syntax ==="
$chk = & "C:\Program Files\nodejs\node.exe" --check "C:\qq-bridge\src\bridge.js" 2>&1
$lines += ("SYNTAX_EXIT=" + $LASTEXITCODE)
if ($chk) { $lines += ($chk -join ' ') }
$lines += ""
$lines += "=== markers ==="
Select-String -Path "C:\qq-bridge\src\bridge.js" -Pattern "ATONLY-FIX-v2" | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
