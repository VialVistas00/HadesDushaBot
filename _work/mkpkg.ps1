$ErrorActionPreference = "Continue"
$nmRoot = "C:\Users\HPCT\.dsh\profiles\node_modules"
$pkgDir = Join-Path $nmRoot "qq-agent-presets"
$src = "C:\qq-bridge\plugins\qq-agent-presets"

New-Item -ItemType Directory -Force -Path $pkgDir | Out-Null

# 拷贝内容
Copy-Item "$src\*" $pkgDir -Recurse -Force -ErrorAction SilentlyContinue
Write-Output "copied"

# 确保 package.json 有 name
$pkgJson = Join-Path $pkgDir "package.json"
if (Test-Path $pkgJson) {
    Write-Output "--- 现有 package.json ---"
    Get-Content $pkgJson | ForEach-Object { Write-Output ("  " + $_) }
} else {
    Write-Output "  (无 package.json，创建)"
    $j = @{ name = "qq-agent-presets"; version = "1.0.0"; type = "module"; main = "qq-tool-restrict.mjs" } | ConvertTo-Json
    Set-Content -Path $pkgJson -Value $j -Encoding UTF8
}

Write-Output ""
Write-Output "=== 结果 ==="
Get-ChildItem $pkgDir | ForEach-Object { Write-Output ("  " + $_.Name + "  " + $_.Length + "B") }
