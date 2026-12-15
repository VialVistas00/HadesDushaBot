$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\prompt.txt"
$lines = @()

$f = "C:\qq-bridge\src\bridge.js"
$all = Get-Content $f -Encoding UTF8

$lines += "=== L4880-4940（唤醒提示构造）==="
for ($i = 4879; $i -lt [Math]::Min(4941, $all.Count); $i++) {
    $lines += ("  " + ($i+1) + ": " + $all[$i])
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
