$ErrorActionPreference = "Continue"
Write-Output "=== DSH 是否已装 ==="
$paths = @(
  "C:\Program Files\DeepSeek Harness",
  "C:\Users\HPCT\AppData\Local\Programs\DeepSeek Harness",
  "C:\Users\HPCT\.dsh"
)
foreach ($p in $paths) {
    if (Test-Path $p) { Write-Output ("  [存在] " + $p) } else { Write-Output ("  [--]   " + $p) }
}
Write-Output ""
Write-Output "=== 桌面上的 DeepSeek Harness ==="
$d = "C:\Users\HPCT\Desktop"
if (Test-Path $d) {
    Get-ChildItem $d -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*eepSeek*" -or $_.Name -like "*DSH*" } | ForEach-Object { Write-Output ("  " + $_.Name) }
}
Write-Output ""
Write-Output "=== 全局 npm 包 ==="
$npm = "C:\Program Files\nodejs\npm.cmd"
if (Test-Path $npm) { & $npm ls -g --depth=0 2>&1 | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_) } }
Write-Output ""
Write-Output "=== .dsh 目录内容 ==="
$dsh = "C:\Users\HPCT\.dsh"
if (Test-Path $dsh) { Get-ChildItem $dsh | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.Name) } }
