$ErrorActionPreference = "Continue"
$root = "C:\NeroNet"
$starter = Join-Path $root "scripts\Start-NeroNet.ps1"
Write-Output ("starter_exists=" + (Test-Path $starter))

# 后台启动，不阻塞
$p = Start-Process -FilePath "powershell.exe" `
     -ArgumentList @("-NoProfile","-ExecutionPolicy","Bypass","-File",$starter) `
     -WorkingDirectory $root -WindowStyle Normal -PassThru
Write-Output ("launched_pid=" + $p.Id)

Start-Sleep -Seconds 20
Write-Output "--- 进程 ---"
Get-Process node,powershell -ErrorAction SilentlyContinue | Select-Object -First 8 | ForEach-Object { Write-Output ("  " + $_.ProcessName + " pid=" + $_.Id) }
Write-Output "--- 端口 ---"
foreach ($port in @(5099,5100,3000,3001)) {
    $c = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { Write-Output ("  " + $port + " LISTEN") } else { Write-Output ("  " + $port + " -") }
}
Write-Output "--- data 目录 ---"
$dataDir = Join-Path $root "data"
if (Test-Path $dataDir) {
    Get-ChildItem $dataDir | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.Name) }
} else { Write-Output "  (data 目录尚未创建)" }
