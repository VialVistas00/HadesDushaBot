$ErrorActionPreference = "Continue"
$cfgPath = "C:\NeroNet\data\config\onebot_3040423776.json"
$raw = Get-Content $cfgPath -Raw -ErrorAction SilentlyContinue
Write-Output "=== 配置原文（前 40 行）==="
($raw -split "`n") | Select-Object -First 40 | ForEach-Object { Write-Output $_ }
