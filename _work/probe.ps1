$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\probe.txt"
$lines = @()

# 看 qq-activity.log，它会记录唤醒原因和模型动作
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Tail 40 -ErrorAction SilentlyContinue
$lines += "=== qq-activity.log 最近 40 行 ==="
if ($act) { $lines += $act } else { $lines += "(空)" }

$lines += ""
$lines += "=== bridge.out 最近 25 行 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 25)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
