$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\cmp.txt"
$lines = @()

$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8

$lines += "=== 找「工具已发送消息，跳过自动转发」这句 ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "工具已发送消息|跳过自动转发") {
        $lines += ("  L" + ($i+1) + ": " + $all[$i].Trim())
    }
}

$lines += ""
$lines += "=== 找 SEND_TOOL_RE 匹配与记录 ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "SEND_TOOL_RE") {
        $lines += ("  L" + ($i+1) + ": " + $all[$i].Trim().Substring(0,[Math]::Min(130,$all[$i].Trim().Length)))
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
