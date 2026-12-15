$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\observe.txt"
$lines = @()

# 记录起点
$start = Get-Date
$lines += "观察起点: " + $start.ToString("HH:mm:ss")

# 等 180 秒
Start-Sleep -Seconds 180

$lines += "观察终点: " + (Get-Date).ToString("HH:mm:ss")
$lines += ""
$lines += "=== 期间 bridge 日志 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
if ($b) { $lines += $b } else { $lines += "(空)" }

$lines += ""
$lines += "=== 关键统计 ==="
$all = $b -join "`n"
$lines += "  已投递消息数: " + ([regex]::Matches($all, "已投递")).Count
$lines += "  agent 回复数: " + ([regex]::Matches($all, "agent 回复")).Count
$lines += "  发送失败数: " + ([regex]::Matches($all, "发送失败")).Count
$lines += "  知识库调用: " + ([regex]::Matches($all, "hades")).Count

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "observed"
