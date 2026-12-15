$ErrorActionPreference = "Continue"
$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"

Write-Output "=== dsh --profile web --print-tools（或类似）==="
& cmd /c "`"$cli`" --profile web --help 2>&1" 2>&1 | Select-Object -First 25 | ForEach-Object { Write-Output ("  " + $_) }
