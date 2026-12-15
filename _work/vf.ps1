$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\vf.txt"
$lines = @()
$p = "C:\qq-bridge\src\bridge.js"
$c = Get-Content $p -Encoding UTF8
$lines += "=== ATONLY-FIX 标记位置 ==="
$i = 0
foreach ($l in $c) {
    $i++
    if ($l -match "ATONLY-FIX") { $lines += ("  L" + $i + ": " + $l.TrimEnd()) }
}
$lines += ""
$lines += "=== 修复后的 triggers 段 ==="
$idx = 0
for ($j = 0; $j -lt $c.Count; $j++) {
    if ($c[$j] -match "ATONLY-FIX\] obey pickWakeTriggersV2") { $idx = $j; break }
}
for ($j = $idx - 2; $j -lt [Math]::Min($idx + 45, $c.Count); $j++) {
    $lines += ("  L" + ($j+1) + ": " + $c[$j].TrimEnd())
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
