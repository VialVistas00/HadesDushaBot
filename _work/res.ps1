$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\res.txt"
$lines = @()

$lines += "=== bridge 日志 ==="
$lines += (Get-Content "C:\qq-bridge\logs\bridge.out" -Encoding UTF8 -ErrorAction SilentlyContinue | Select-Object -Skip 9 | Select-Object -First 25)

$lines += ""
$lines += "=== 最近工具调用（含是否发送）==="
$tc = Get-Content "C:\qq-bridge\state\tool-calls.jsonl" -Tail 20 -ErrorAction SilentlyContinue
foreach ($l in $tc) {
    if ($l -match '"type":"call"') {
        try {
            $j = $l | ConvertFrom-Json
            $lines += ("  " + $j.time.Substring(11,8) + "  " + $j.key + "  " + $j.tool)
        } catch {}
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
