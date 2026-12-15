$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\g433.txt"
$lines = @()

$lines += "=== config.json 白名单 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$lines += ("  allow.groups = " + ($cfg.allow.groups -join ", "))
$lines += ("  deny.groups  = " + ($cfg.deny.groups -join ", "))
$lines += ("  allowAllWhenEmpty = " + $cfg.allowAllWhenEmpty)
$lines += ("  mode = " + $cfg.mode)

$lines += ""
$lines += "=== 433850751 是否被禁言 ==="
$tok = "OfeU1Qmb9aZjw690nyKN0bAX8hIV4BXOUsWl4VsQKEI"
$r = & curl.exe -s --max-time 10 -H "Authorization: Bearer $tok" "http://127.0.0.1:3000/get_group_member_info?group_id=433850751&user_id=3040423776" 2>&1
$lines += ("  " + $r)

$lines += ""
$lines += "=== bridge 日志里 433850751 的记录 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
$hit = $b | Where-Object { $_ -match "433850751" }
if ($hit) { $lines += ($hit | Select-Object -Last 15) } else { $lines += "  (无任何记录)" }

$lines += ""
$lines += "=== 当前所有会话状态 ==="
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Tail 20 -ErrorAction SilentlyContinue
$lines += ($act | Where-Object { $_ -match "433850751|958971920" } | Select-Object -Last 10)

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
