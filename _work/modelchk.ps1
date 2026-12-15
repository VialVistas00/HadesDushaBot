$ErrorActionPreference = "Continue"

Write-Output "=== bridge 完整日志（最新）==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 20 | ForEach-Object { Write-Output ("  " + $_) }

Write-Output ""
Write-Output "=== 当前模型配置 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
Write-Output ("  provider=" + $cfg.dsh.provider)
Write-Output ("  model=" + $cfg.dsh.model)
Write-Output ("  reasoningEffort=" + $cfg.dsh.reasoningEffort)
Write-Output ("  preset=" + $cfg.agentPreset)

Write-Output ""
Write-Output "=== 可用模型里哪些支持工具调用 ==="
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$c = Get-Content $patch -Raw -Encoding UTF8
if ($c -match "id:\s*deepseek-v4-pro") { Write-Output "  [有] deepseek-v4-pro" }
if ($c -match "id:\s*deepseek-v4-flash") { Write-Output "  [有] deepseek-v4-flash" }
