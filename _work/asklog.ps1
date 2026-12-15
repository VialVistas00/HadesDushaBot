$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\asklog.txt"
$lines = @()

# 从 activity 里提取所有 @ 提问（这些是真实需求）
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Encoding UTF8 -ErrorAction SilentlyContinue
$ats = $act | Where-Object { $_ -match "@你|@杜莎" } | Select-Object -Last 40
$lines += "=== 历史 @ 提问 ==="
$lines += $ats

$lines += ""
$lines += "=== 机器人回答过但可能不完整的（含「没有/查不到/不明确/没写明」）==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
$gap = $b | Where-Object { $_ -match "没写明|没查到|查不到|没有完整|不明确|资料库里没|没展开|不确定" } | Select-Object -Last 25
$lines += $gap

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
