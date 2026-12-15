$ErrorActionPreference = "Continue"
Write-Output "=== start.bat ==="
Get-Content "C:\NeroNet\start.bat" -ErrorAction SilentlyContinue | Select-Object -First 30 | ForEach-Object { Write-Output $_ }
Write-Output ""
Write-Output "=== README 前 30 行 ==="
Get-Content "C:\NeroNet\README.md" -ErrorAction SilentlyContinue -TotalCount 30 | ForEach-Object { Write-Output $_ }
