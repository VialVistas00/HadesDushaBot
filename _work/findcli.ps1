$ErrorActionPreference = "Continue"
Write-Output "=== 找 dsh CLI ==="
$appDir = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness"
Write-Output "--- resources 下的可执行 ---"
Get-ChildItem "$appDir\resources" -ErrorAction SilentlyContinue | Select-Object -First 15 | ForEach-Object { Write-Output ("  " + $_.Name) }

Write-Output ""
Write-Output "--- 找 dsh.cmd / dsh.js ---"
Get-ChildItem $appDir -Recurse -Include "dsh.cmd","dsh.js","dsh.ps1","cli.js" -ErrorAction SilentlyContinue | Select-Object -First 8 | ForEach-Object { Write-Output ("  " + $_.FullName) }
