$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\onebotmcp.txt"
$lines = @()

$lines += "=== qq-bridge 里的 onebot MCP 文件 ==="
Get-ChildItem "C:\qq-bridge\src" -File | Where-Object { $_.Name -match "onebot|mcp" } | ForEach-Object { $lines += ("  src\" + $_.Name + "  " + $_.Length + "B") }
Get-ChildItem "C:\qq-bridge\scripts" -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -match "onebot|mcp" } | ForEach-Object { $lines += ("  scripts\" + $_.Name + "  " + $_.Length + "B") }
Get-ChildItem "C:\qq-bridge" -File -Filter "*.mjs" -ErrorAction SilentlyContinue | ForEach-Object { $lines += ("  " + $_.Name) }

$lines += ""
$lines += "=== 是否已有 mcp-onebot-safe.js ==="
$p = "C:\qq-bridge\src\mcp-onebot-safe.js"
$lines += ("  exists = " + (Test-Path $p))

$lines += ""
$lines += "=== setup-dsh.mjs 是否存在（它会安装 onebot MCP）==="
$sp = "C:\qq-bridge\scripts\setup-dsh.mjs"
$lines += ("  exists = " + (Test-Path $sp))

$lines += ""
$lines += "=== profile patch 里是否已有 mcp-onebot ==="
$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$c = Get-Content $patch -Raw -Encoding UTF8
$lines += ("  mcp-onebot 出现次数 = " + ([regex]::Matches($c, "mcp-onebot")).Count)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
