$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\recent.txt"
$lines = @()

$lines += "=== 最近 30 条工具调用 ==="
$tc = Get-Content "C:\qq-bridge\state\tool-calls.jsonl" -Tail 60 -ErrorAction SilentlyContinue
foreach ($l in $tc) {
    try {
        $j = $l | ConvertFrom-Json
        if ($j.type -eq "call") {
            $a = $j.args
            if ($a.Length -gt 90) { $a = $a.Substring(0,90) }
            $lines += ("  " + $j.time.Substring(11,8) + " " + $j.tool + " " + $a)
        }
    } catch {}
}

$lines += ""
$lines += "=== bridge 日志最近 15 行 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Last 15)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
