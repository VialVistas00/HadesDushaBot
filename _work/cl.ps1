$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\clean-result.txt"
$lines = @()
$stateDir = "C:\qq-bridge\state"

Stop-ScheduledTask -TaskName "QqBridge" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*bridge.js*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 2

$bak = "C:\qq-bridge\state\.bak-" + (Get-Date -Format "HHmmss")
New-Item -ItemType Directory -Force -Path $bak | Out-Null
Get-ChildItem $stateDir -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -ne "console-token" } | ForEach-Object {
    Move-Item $_.FullName (Join-Path $bak $_.Name) -Force -ErrorAction SilentlyContinue
}

Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 25

$lines += "=== 清理后 state ==="
$lines += (Get-ChildItem $stateDir -ErrorAction SilentlyContinue | ForEach-Object { $_.Name })
$lines += ""
$lines += "=== 重启日志 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 18)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
