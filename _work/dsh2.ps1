$ErrorActionPreference = "Continue"
Write-Output "=== profiles ==="
Get-ChildItem "C:\Users\HPCT\.dsh\profiles" -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name) }

Write-Output ""
Write-Output "=== DSH 安装位置 ==="
$app = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness"
Get-ChildItem $app -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.Name) }

Write-Output ""
Write-Output "=== DSH 是否在运行 ==="
Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like "*DeepSeek*" -or $_.ProcessName -like "*dsh*" } | Select-Object -First 5 | ForEach-Object { Write-Output ("  " + $_.ProcessName + " pid=" + $_.Id) }

Write-Output ""
Write-Output "=== 监听端口（DSH 常用） ==="
& netstat -ano | Select-String ":53700|:3080|:3010" | Select-Object -First 5 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
