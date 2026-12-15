$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\sendtool.txt"
$lines = @()
$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8

$lines += "=== 不自动转发的判断处 ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "不自动转发") { $lines += ("  L" + ($i+1) + ": " + $all[$i].Trim()) }
}

$lines += ""
$lines += "=== reserved2 的发送工具名 ==="
$all | Select-String -Pattern "qq_send|qq_reply|send_message|mcp__onebot" | Select-Object -First 15 | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim().Substring(0,[Math]::Min(110,$_.Line.Trim().Length))) }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
