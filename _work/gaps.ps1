$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\gaps.txt"
$lines = @()

$lines += "=== 1. bridge.out 里出现「查不到/没查到/没展开/资料库」的回复 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
$hits = $b | Where-Object { $_ -match "没查到|查不到|没有查到|资料库里没|没展开|未收录|查不到|暂无" }
if ($hits) { $lines += ($hits | Select-Object -Last 30) } else { $lines += "  (无)" }

$lines += ""
$lines += "=== 2. qq-activity.log 里的同类 ==="
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Encoding UTF8 -ErrorAction SilentlyContinue
$h2 = $act | Where-Object { $_ -match "没查到|查不到|没有查到|资料库里没|没展开|未收录|暂无" }
if ($h2) { $lines += ($h2 | Select-Object -Last 30) } else { $lines += "  (无)" }

$lines += ""
$lines += "=== 3. 曾问过的问题（从 activity 的「消息已入未读」提取）==="
$qs = $act | Where-Object { $_ -match "消息已入未读" } | Select-Object -Last 40
if ($qs) { $lines += $qs } else { $lines += "  (无)" }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
