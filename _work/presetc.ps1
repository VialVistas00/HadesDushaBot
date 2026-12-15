$ErrorActionPreference = "Continue"
Write-Output "=== 检查 preset 里是否有工具白名单限制 ==="
$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$c = Get-Content $p -Raw -Encoding UTF8

Write-Output "--- 是否含 tools 配置段 ---"
($c -split "`n") | Select-String -Pattern "tools:|allow:|deny:|restrict" | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }

Write-Output ""
Write-Output "--- plugin 列表 ---"
($c -split "`n") | Select-String -Pattern "^\s*- id:" | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
