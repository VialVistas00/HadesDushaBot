$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\ct.txt"
$lines = @()
$p = "C:\qq-bridge\state\console-token"
$lines += "console-token 存在: " + (Test-Path $p)
if (Test-Path $p) {
    $t = (Get-Content $p -Raw -ErrorAction SilentlyContinue).Trim()
    $lines += ("  len=" + $t.Length + "  " + $(if($t.Length -gt 8){$t.Substring(0,4) + "***" + $t.Substring($t.Length-4)}else{"***"}))
}
$lines += ""
$lines += "consolePort = " + (Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json).consolePort
$lines += ""
$lines += "=== agentTokenOk 校验逻辑 ==="
$c = Get-Content "C:\qq-bridge\src\bridge.js" -Encoding UTF8
$i = 0
$inFn = $false
foreach ($l in $c) {
    $i++
    if ($l -match "function agentTokenOk") { $inFn = $true; $start = $i }
    if ($inFn -and $i -le ($start + 14)) { $lines += ("  L" + $i + ": " + $l.TrimEnd()) }
    if ($inFn -and $i -gt ($start + 14)) { $inFn = $false }
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
