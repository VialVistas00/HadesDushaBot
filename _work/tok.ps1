$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\tok.txt"
$lines = @()
$lines += "=== config.json 顶层键 ==="
$cfg = Get-Content "C:\qq-bridge\config.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$cfg.PSObject.Properties.Name | ForEach-Object { $lines += ("  " + $_) }

$lines += ""
$lines += "=== token 相关值（脱敏）==="
$cfg.PSObject.Properties | Where-Object { $_.Name -match "[Tt]oken|[Ss]ecret|[Aa]uth" } | ForEach-Object {
    $v = [string]$_.Value
    $mask = if ($v.Length -gt 8) { $v.Substring(0,4) + "***" + $v.Substring($v.Length-4) } else { "***" }
    $lines += ("  " + $_.Name + " = " + $mask + "  len=" + $v.Length)
}

$lines += ""
$lines += "=== bridge 里 x-agent-token 的校验逻辑 ==="
$c = Get-Content "C:\qq-bridge\src\bridge.js" -Encoding UTF8
$i = 0
foreach ($l in $c) {
    $i++
    if ($l -match "x-agent-token" -and ($l -match "===|!==|verify|check|AGENT")) {
        $lines += ("  L" + $i + ": " + $l.TrimEnd().Substring(0, [Math]::Min(150, $l.TrimEnd().Length)))
        if ($lines.Count -gt 40) { break }
    }
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
