$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\wake.txt"
$lines = @()

$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$lines += "=== config.json 关键字段 ==="
$lines += ("  mode = " + $cfg.mode)
$lines += ("  agentPreset = " + $cfg.agentPreset)
$lines += ""
$lines += "=== socialV2 ==="
$lines += ($cfg.socialV2 | ConvertTo-Json -Depth 8)

$lines += ""
$lines += "=== state 目录 ==="
Get-ChildItem "C:\qq-bridge\state" -File -ErrorAction SilentlyContinue | ForEach-Object { $lines += ("  " + $_.Name + "  " + [math]::Round($_.Length/1KB,1) + "KB") }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
