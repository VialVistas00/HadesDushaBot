$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\wakecheck.txt"
$lines = @()

$lines += "=== config.json 里 socialV2 实际内容 ==="
$c = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if ($c.socialV2) {
    $lines += ($c.socialV2 | ConvertTo-Json -Depth 6)
} else {
    $lines += "(socialV2 缺失)"
}

$lines += ""
$lines += "=== bridge 代码里唤醒判断逻辑 ==="
$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8
# 找 wakeTrigger / shouldWake 的判定函数
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "function.*(wakeTrigger|shouldWake|classifyWake)|const.*wakeTrigger\s*=") {
        $lines += ("  L" + ($i+1) + ": " + $all[$i].Trim())
    }
}

$lines += ""
$lines += "=== 模式判断：当前是否走了 chat 直通 ==="
$lines += ($all | Select-String -Pattern "模式: chat|mode === 'chat'|reserved2" | Select-Object -First 8 | ForEach-Object { "  L" + $_.LineNumber + ": " + $_.Line.Trim() })

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
