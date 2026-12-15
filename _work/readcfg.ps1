$ErrorActionPreference = "Continue"

$cfgPath = "C:\qq-bridge\config.json"
$raw = Get-Content $cfgPath -Raw -Encoding UTF8
$cfg = $raw | ConvertFrom-Json

Write-Output "=== 当前 socialV2 配置 ==="
if ($cfg.socialV2) { $cfg.socialV2 | ConvertTo-Json -Depth 6 } else { Write-Output "  (无 socialV2 段)" }

Write-Output ""
Write-Output "=== 顶层键 ==="
$cfg.PSObject.Properties.Name | ForEach-Object { Write-Output ("  " + $_) }
