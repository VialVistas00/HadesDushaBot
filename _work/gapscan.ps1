$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\gapscan.txt"
$lines = @()

$lines += "=== 1. 工具调用统计（清空后至今）==="
$tc = Get-Content "C:\qq-bridge\state\tool-calls.jsonl" -ErrorAction SilentlyContinue
$stat = @{}
foreach ($l in $tc) {
    try {
        $j = $l | ConvertFrom-Json
        if ($j.type -eq "call") {
            if (-not $stat.ContainsKey($j.tool)) { $stat[$j.tool] = 0 }
            $stat[$j.tool]++
        }
    } catch {}
}
foreach ($k in ($stat.Keys | Sort-Object)) { $lines += ("  " + $k + ": " + $stat[$k]) }
if ($stat.Count -eq 0) { $lines += "  (无调用记录)" }

$lines += ""
$lines += "=== 2. 日志里含「查不到/没有/不确定」的回答 ==="
$b = Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue
$gap = $b | Where-Object { $_ -match "查不到|没查到|没有找到|资料库里没|不确定|不清楚|没有相关|无法确定|没有收录" }
if ($gap) { $lines += ($gap | Select-Object -Last 20) } else { $lines += "  (无)" }

$lines += ""
$lines += "=== 3. bridge 日志最近 25 行 ==="
$lines += ($b | Select-Object -Last 25)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
