$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\api.txt"
$lines = @()
$p = "C:\qq-bridge\src\bridge.js"
$c = Get-Content $p -Encoding UTF8

$lines += "=== wake 相关 API 路由 ==="
$i = 0
foreach ($l in $c) {
    $i++
    if ($l -match "api/(wake|social)" -and $l -match "pathname|===|startsWith") {
        $lines += ("  L" + $i + ": " + $l.TrimEnd().Substring(0, [Math]::Min(160, $l.TrimEnd().Length)))
    }
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
