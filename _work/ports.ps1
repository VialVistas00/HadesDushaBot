$ErrorActionPreference = "Continue"
Write-Output "=== 所有监听端口 ==="
& netstat -ano | Select-String "LISTENING" | ForEach-Object {
    $line = $_.Line.Trim()
    if ($line -match "127\.0\.0\.1:(\d+)") { Write-Output ("  " + $matches[1]) }
} | Sort-Object -Unique | Select-Object -First 20

Write-Output ""
Write-Output "=== 详细 ==="
& netstat -ano | Select-String "LISTENING" | Select-Object -First 25 | ForEach-Object { Write-Output ("  " + $_.Line.Trim()) }
