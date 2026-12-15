$ErrorActionPreference = "Continue"
$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$c = Get-Content $p -Raw -Encoding UTF8
Write-Output ("persona_size=" + $c.Length)
Write-Output ""
Write-Output "=== 是否提到 hades_recipe / hades_search ==="
if ($c -match "hades_recipe") { Write-Output "  [OK] 提到 hades_recipe" } else { Write-Output "  [--] 未提 hades_recipe" }
if ($c -match "hades_search") { Write-Output "  [OK] 提到 hades_search" } else { Write-Output "  [--] 未提 hades_search" }
if ($c -match "mcp__hades-kb__") { Write-Output "  [OK] 提到完整工具名前缀" } else { Write-Output "  [--] 未提完整工具名" }
