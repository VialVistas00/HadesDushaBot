$ErrorActionPreference = "Continue"

# 备份现有 config
$cfgBak = "C:\qq-bridge\config.json.preserved"
if (Test-Path "C:\qq-bridge\config.json") { Copy-Item "C:\qq-bridge\config.json" $cfgBak -Force; Write-Output "config_preserved" }

# 备份整个旧目录
$oldBak = "C:\qq-bridge.local-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Move-Item "C:\qq-bridge" $oldBak -Force
Write-Output ("old_moved_to=" + $oldBak)

# 解压新版源码
& tar -xzf "C:\Users\HPCT\qb-src.tar.gz" -C "C:\"
Write-Output "src_extracted"

# 解压 node_modules
& tar -xzf "C:\Users\HPCT\qb-nm.tar.gz" -C "C:\qq-bridge"
Write-Output "nm_extracted"

# 恢复 config 和 logs 目录
New-Item -ItemType Directory -Force -Path "C:\qq-bridge\logs" | Out-Null
New-Item -ItemType Directory -Force -Path "C:\qq-bridge\workspace" | Out-Null
New-Item -ItemType Directory -Force -Path "C:\qq-bridge\state" | Out-Null
if (Test-Path $cfgBak) { Copy-Item $cfgBak "C:\qq-bridge\config.json" -Force; Write-Output "config_restored" }

Write-Output ""
Write-Output "=== 关键文件 ==="
foreach ($f in @("src\bridge.js","src\onebot-conn.js","src\onebot-ws-client.js","src\onebot-config.js","src\mcp-onebot-safe.js","node_modules","config.json","dsh\agent-presets\hades-qa\agent.cordis.yml","plugins\qq-agent-presets\qq-tool-restrict.mjs")) {
    $p = Join-Path "C:\qq-bridge" $f
    if (Test-Path $p) { Write-Output ("  [OK] " + $f) } else { Write-Output ("  [--] " + $f) }
}
