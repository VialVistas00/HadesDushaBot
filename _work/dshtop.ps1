$ErrorActionPreference = "Continue"

$cli = "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd"

# 用 dsh 的 agent 子命令做一次非交互式调用，看它能不能看到 hades 工具
Write-Output "=== dsh 子命令列表 ==="
& cmd /c "`"$cli`" --help 2>&1" 2>&1 | Select-Object -First 40 | ForEach-Object { Write-Output ("  " + $_) }
