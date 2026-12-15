$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\qa.txt"
$lines = @()

$lines += "=== activity 里的提问与回答（最近 40 条）==="
$act = Get-Content "C:\qq-bridge\state\qq-activity.log" -Encoding UTF8 -ErrorAction SilentlyContinue
$lines += ($act | Select-Object -Last 40)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
