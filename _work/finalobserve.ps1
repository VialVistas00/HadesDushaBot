$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\final-observe.txt"
$lines = @()

# 清理会话状态（让 preset 重新解析）
Stop-ScheduledTask -TaskName "QqBridge" -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*bridge.js*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 2

$stateDir = "C:\qq-bridge\state"
$bak = "C:\qq-bridge\state\.bak2-" + (Get-Date -Format "HHmmss")
New-Item -ItemType Directory -Force -Path $bak | Out-Null
Get-ChildItem $stateDir -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -notin @("console-token", "mode.json") } |
    ForEach-Object { Move-Item $_.FullName (Join-Path $bak $_.Name) -Force -ErrorAction SilentlyContinue }

Remove-Item "C:\qq-bridge\logs\bridge.out" -Force -ErrorAction SilentlyContinue
Start-ScheduledTask -TaskName "QqBridge"
Write-Output "restarted, observing 150s..."
Start-Sleep -Seconds 150

$lines += "=== bridge 日志 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
if ($b) { $lines += $b } else { $lines += "(空)" }

$lines += ""
$lines += "=== 统计 ==="
$all = $b -join "`n"
$lines += "  已投递: " + ([regex]::Matches($all, "已投递")).Count
$lines += "  agent 回复: " + ([regex]::Matches($all, "agent 回复")).Count
$lines += "  唤醒: " + ([regex]::Matches($all, "唤醒")).Count

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
