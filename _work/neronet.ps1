$ErrorActionPreference = "Continue"
$zip = "C:\Users\HPCT\NeroNet-win.zip"
$dest = "C:\NeroNet"

if (Test-Path $dest) {
    $bak = "C:\NeroNet.old-" + (Get-Date -Format "yyyyMMdd-HHmmss")
    Move-Item $dest $bak -Force
    Write-Output ("moved_old_to=" + $bak)
}

Expand-Archive -Path $zip -DestinationPath "C:\" -Force
Write-Output "expanded"

# 找实际目录（zip 里可能有外层目录）
if (Test-Path $dest) {
    Write-Output "--- C:\NeroNet 内容 ---"
    Get-ChildItem $dest | Select-Object -First 20 | ForEach-Object { Write-Output ("  " + $_.Name) }
    Write-Output "--- 关键文件 ---"
    foreach ($f in @("start.bat","stop.bat","app","node")) {
        $p = Join-Path $dest $f
        if (Test-Path $p) { Write-Output ("  [OK] " + $f) } else { Write-Output ("  [--] " + $f) }
    }
} else {
    Write-Output "--- C:\ 下的 NeroNet 相关目录 ---"
    Get-ChildItem "C:\" -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*eroNet*" } | ForEach-Object { Write-Output ("  " + $_.FullName) }
}
