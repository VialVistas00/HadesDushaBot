$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\gate.txt"
$lines = @()
$p = "C:\qq-bridge\src\bridge.js"
$c = Get-Content $p -Encoding UTF8
$lines += "=== L4570-4605 插错的位置 ==="
for ($j = 4569; $j -lt [Math]::Min(4606, $c.Count); $j++) {
    $lines += ("  L" + ($j+1) + ": " + $c[$j].TrimEnd())
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
