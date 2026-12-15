$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\ord.txt"
$lines = @()
$p = "C:\qq-bridge\src\bridge.js"
$c = Get-Content $p -Encoding UTF8
$lines += "=== L5405-5450 顺序 ==="
for ($i = 5404; $i -lt [Math]::Min(5451, $c.Count); $i++) {
    $lines += ("  L" + ($i+1) + ": " + $c[$i].TrimEnd())
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
