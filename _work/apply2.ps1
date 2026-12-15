$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\fa2.txt"
$lines = @()
$r = & "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\fa2.js" 2>&1
$lines += $r
$lines += "=== syntax ==="
$chk = & "C:\Program Files\nodejs\node.exe" --check "C:\qq-bridge\src\bridge.js" 2>&1
$lines += ("SYNTAX_EXIT=" + $LASTEXITCODE)
if ($chk) { $lines += $chk }
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
