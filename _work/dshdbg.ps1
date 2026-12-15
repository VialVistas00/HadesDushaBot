$ErrorActionPreference = "Continue"
$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"

Write-Output "=== dsh.cmd 内容 ==="
Get-Content $cli -ErrorAction SilentlyContinue | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== dsh web --help ==="
$out = & cmd /c "`"$cli`" web --help 2>&1" 2>&1
$out | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_) }
