$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\rl.txt"
$lines = @()
$f = "C:\qq-bridge\plugins\qq-agent-presets\qq-tool-restrict.mjs"
$all = Get-Content $f -Encoding UTF8

$lines += "=== SAFE_PREFIXES 定义 ==="
for ($i = 0; $i -lt $all.Count; $i++) {
    if ($all[$i] -match "SAFE_PREFIXES\s*=\s*\[") {
        for ($j = $i; $j -lt [Math]::Min($i + 15, $all.Count); $j++) {
            $lines += ("  " + ($j+1) + ": " + $all[$j])
            if ($all[$j] -match "^\s*\]") { break }
        }
        break
    }
}

$lines += ""
$lines += "=== 是否有守卫拒绝发送工具的逻辑 ==="
$all | Select-String -Pattern "guard|deny|not in|不在" | Select-Object -First 10 | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim().Substring(0,[Math]::Min(100,$_.Line.Trim().Length))) }

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
