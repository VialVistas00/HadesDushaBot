$ErrorActionPreference = "Continue"
$r = & "C:\Program Files\nodejs\node.exe" "C:\Users\HPCT\fix_atonly.js" 2>&1
$r | ForEach-Object { Write-Output $_ }
Write-Output "=== 语法检查 ==="
& "C:\Program Files\nodejs\node.exe" --check "C:\qq-bridge\src\bridge.js" 2>&1
Write-Output ("SYNTAX_EXIT=" + $LASTEXITCODE)
