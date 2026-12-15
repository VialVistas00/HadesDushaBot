$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\detail.txt"
$lines = @()

$lines += "=== tool-calls 完整记录（433850751 最近的）==="
$tc = Get-Content "C:\qq-bridge\state\tool-calls.jsonl" -ErrorAction SilentlyContinue |
      Where-Object { $_ -match "433850751" } | Select-Object -Last 14
foreach ($l in $tc) {
    try {
        $j = $l | ConvertFrom-Json
        if ($j.type -eq "call") {
            $a = $j.args
            if ($a.Length -gt 150) { $a = $a.Substring(0,150) }
            $lines += ("  " + $j.time.Substring(11,8) + " CALL " + $j.tool)
            $lines += ("        args: " + $a)
        } else {
            $lines += ("  " + $j.time.Substring(11,8) + " RES  " + $j.tool + " ok=" + $j.ok + $(if($j.error){" err=" + $j.error}else{""}))
        }
    } catch {}
}

$lines += ""
$lines += "=== qq-activity 里 433850751 的最近记录 ==="
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -ErrorAction SilentlyContinue |
       Where-Object { $_ -match "433850751" } | Select-Object -Last 8
$lines += $act

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
