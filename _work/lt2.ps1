$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\lt2.txt"
$lines = @()
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$tok = $cfg.authToken
$hdr = @{ "x-agent-token" = $tok; "Content-Type" = "application/json" }

$lines += "=== 测试 1：尝试打开 nameMention/question/anyMessage + active 模式 ==="
$body = @{
    key = "group:433850751"
    mode = "active"
    triggers = @{ atMention = $false; nameMention = $true; question = $true; anyMessage = $true }
} | ConvertTo-Json -Depth 6

try {
    $r = Invoke-RestMethod -Uri "http://127.0.0.1:3100/api/socialV2/wake-config" -Method Post -Body $body -Headers $hdr -TimeoutSec 15
    $lines += "  返回 triggers:"
    $lines += ($r.state.triggers | ConvertTo-Json -Depth 5)
    $lines += ("  mode = " + $r.state.mode)
} catch {
    $lines += ("  失败: " + $_.Exception.Message)
}

$lines += ""
$lines += "=== 测试 2：读回当前状态确认 ==="
try {
    $g = Invoke-RestMethod -Uri "http://127.0.0.1:3100/api/socialV2/state?key=group:433850751" -Method Get -Headers $hdr -TimeoutSec 15
    $lines += ($g | ConvertTo-Json -Depth 6)
} catch {
    $lines += ("  失败: " + $_.Exception.Message)
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
