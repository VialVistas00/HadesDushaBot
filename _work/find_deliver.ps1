$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\wake2.txt"
$lines = @()

$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8

# 找真正用于「被@唤醒」的提示（不是控制台提醒那条）
$lines += "=== 找 wakePrompt / 唤醒投递的核心函数 ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "deliverPrompt\(key|function deliverPrompt|async function deliverPrompt") {
        $lines += ("  L" + ($i+1) + ": " + $all[$i].Trim())
    }
}

$lines += ""
$lines += "=== 找含「唤醒」的提示构造 ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "【唤醒】|唤醒提示|wakeText|buildWake") {
        $lines += ("  L" + ($i+1) + ": " + $all[$i].Trim().Substring(0,[Math]::Min(120,$all[$i].Trim().Length)))
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
