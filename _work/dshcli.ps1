$ErrorActionPreference = "Continue"
$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"
Write-Output ("cli_exists=" + (Test-Path $cli))

Write-Output "=== dsh --version ==="
& $cli --version 2>&1 | Select-Object -First 3 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 是否已有 dsh web 在跑 ==="
& netstat -ano | Select-String ":3080" | Select-Object -First 3 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
