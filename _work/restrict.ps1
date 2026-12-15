$ErrorActionPreference = "Continue"
$f = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
Write-Output "=== SAFE_PREFIXES ==="
Select-String -Path $f -Pattern "SAFE_PREFIXES|mcp__" -ErrorAction SilentlyContinue | Select-Object -First 12 | ForEach-Object { Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

Write-Output ""
Write-Output "=== 是否含 hades-kb ==="
$c = Get-Content $f -Raw -Encoding UTF8
if ($c -match "hades-kb") { Write-Output "  [OK] 白名单含 hades-kb" } else { Write-Output "  [问题] 白名单不含 hades-kb！" }
