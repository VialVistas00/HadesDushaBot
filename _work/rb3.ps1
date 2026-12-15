$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\rb3.txt"
$lines = @()

$lines += "=== 可用备份（按时间倒序）==="
Get-ChildItem "C:\qq-bridge\src" -Filter "bridge.js.bak-*" | Sort-Object LastWriteTime -Descending | Select-Object -First 6 | ForEach-Object {
    $lines += ("  " + $_.Name + "  " + $_.LastWriteTime.ToString("HH:mm:ss") + "  " + [math]::Round($_.Length/1KB,1) + "KB")
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
