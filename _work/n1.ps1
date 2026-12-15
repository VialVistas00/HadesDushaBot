$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\now.txt"
$lines = @()

$lines += "=== bridge 日志（最近 40 行）==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 40
if ($b) { $lines += $b } else { $lines += "(空)" }

$lines += ""
$lines += "=== 关键统计 ==="
$all = ($b -join "`n")
$lines += "  唤醒次数 = " + ([regex]::Matches($all, "唤醒 group")).Count
$lines += "  AI内部输出 = " + ([regex]::Matches($all, "AI 内部输出")).Count
$lines += "  已投递 = " + ([regex]::Matches($all, "已投递")).Count
$lines += "  发送失败 = " + ([regex]::Matches($all, "发送失败")).Count

$lines += ""
$lines += "=== tool-restrict 日志 ==="
$tr = Get-Content "C:\qq-bridge\state\tool-restrict.log" -Tail 8 -ErrorAction SilentlyContinue
if ($tr) { $lines += $tr } else { $lines += "(空)" }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
