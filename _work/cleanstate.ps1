$ErrorActionPreference = "Continue"

# 清空 qq-bridge 的会话状态（让 agent 从零开始，不带旧上下文）
$stateDir = "C:\qq-bridge\state"
Write-Output "=== state 目录内容 ==="
Get-ChildItem $stateDir -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name + "  " + $_.Length + "B") }

# 停止 bridge
Stop-ScheduledTask -TaskName "QqBridge" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 2

# 备份并清理会话映射（保留 console-token）
$bak = "C:\qq-bridge\state\.bak-" + (Get-Date -Format "HHmmss")
New-Item -ItemType Directory -Force -Path $bak | Out-Null
Get-ChildItem $stateDir -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -ne "console-token" } | ForEach-Object {
    Move-Item $_.FullName (Join-Path $bak $_.Name) -Force -ErrorAction SilentlyContinue
    Write-Output ("  moved " + $_.Name)
}

Write-Output ""
Write-Output "=== 清理后 ==="
Get-ChildItem $stateDir -ErrorAction SilentlyContinue | ForEach-Object { Write-Output ("  " + $_.Name) }

# 重启 bridge
Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Start-Sleep -Seconds 25

Write-Output ""
Write-Output "=== 重启后日志 ==="
Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -First 15 | ForEach-Object { Write-Output ("  " + $_) }
