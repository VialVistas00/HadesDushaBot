$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\prereq.txt"
$lines = @()

$lines += "=== index 目录 ==="
Get-ChildItem "D:\hades-kb\index" -File -ErrorAction SilentlyContinue | ForEach-Object { $lines += ("  " + $_.Name + "  " + [math]::Round($_.Length/1KB,1) + "KB") }

$lines += ""
$lines += "=== tools 目录 ==="
Get-ChildItem "D:\hades-kb\tools" -File -Filter "*.py" | ForEach-Object { $lines += ("  " + $_.Name) }

$lines += ""
$lines += "=== data 目录 ==="
Get-ChildItem "D:\hades-kb\data" -File -ErrorAction SilentlyContinue | ForEach-Object { $lines += ("  " + $_.Name) }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
