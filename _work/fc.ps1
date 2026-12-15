$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\fc.txt"
$lines = @()

$p = "C:\qq-bridge\src\bridge.js"
$c = Get-Content $p -Encoding UTF8
$lines += "=== L9030-9070 强制收口函数 ==="
for ($i = 9029; $i -lt [Math]::Min(9071, $c.Count); $i++) {
    $lines += ("  L" + ($i+1) + ": " + $c[$i].TrimEnd())
}
$lines += ""
$lines += "=== 该函数被调用的位置 ==="
$i = 0
foreach ($l in $c) {
    $i++
    if ($l -match "forceAtMentionOnly|enforceHadesWake|coerceHadesWake") {
        $lines += ("  L" + $i + ": " + $l.TrimEnd())
    }
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
