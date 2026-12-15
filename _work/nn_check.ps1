$ErrorActionPreference = "Continue"
Write-Output "=== /status ==="
try {
    $r = Invoke-WebRequest -Uri "http://127.0.0.1:5100/status" -UseBasicParsing -TimeoutSec 10
    Write-Output $r.Content
} catch { Write-Output ("ERR=" + $_.Exception.Message) }

Write-Output ""
Write-Output "=== get_login_info (3000) ==="
try {
    $r2 = Invoke-WebRequest -Uri "http://127.0.0.1:3000/get_login_info" -UseBasicParsing -TimeoutSec 10
    Write-Output $r2.Content
} catch { Write-Output ("ERR=" + $_.Exception.Message) }

Write-Output ""
Write-Output "=== onebot 配置 ==="
$cfgDir = "C:\NeroNet\data\config"
if (Test-Path $cfgDir) {
    Get-ChildItem $cfgDir | ForEach-Object { Write-Output ("  " + $_.Name) }
}
