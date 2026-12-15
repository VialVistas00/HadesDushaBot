$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\g433b.txt"
$lines = @()

$lines += "=== 433850751 最近 30 条活动 ==="
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Encoding UTF8 -ErrorAction SilentlyContinue |
       Where-Object { $_ -match "433850751" } | Select-Object -Last 30
$lines += $act

$lines += ""
$lines += "=== social-v2.json 里 433850751 的 triggers ==="
$sv = Get-Content "C:\qq-bridge\state\social-v2.json" -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
if ($sv) {
    try {
        $j = $sv | ConvertFrom-Json
        $k = "group:433850751"
        $node = $j.$k
        if ($node) {
            $lines += ("  triggers = " + ($node.triggers | ConvertTo-Json -Compress))
            $lines += ("  mode = " + $node.mode)
            $lines += ("  infinite = " + $node.infinite)
        } else {
            $lines += "  (无该群记录)"
            $j.PSObject.Properties | ForEach-Object { $lines += ("  key: " + $_.Name) }
        }
    } catch {
        $lines += ("  解析失败，原始前 800 字：")
        $lines += $sv.Substring(0, [Math]::Min(800, $sv.Length))
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
