$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\mg.txt"
$lines = @()
$lines += (& "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\mg.js" 2>&1)
$lines += "=== syntax ==="
$chk = & "C:\Program Files\nodejs\node.exe" --check "C:\qq-bridge\src\bridge.js" 2>&1
$lines += ("SYNTAX_EXIT=" + $LASTEXITCODE)
if ($chk) { $lines += $chk }
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
