$ErrorActionPreference = "Continue"
$src = "C:\NeroNet-2.0.0-win-x64-with-node"
$dst = "C:\NeroNet"
if (Test-Path $src) {
    if (Test-Path $dst) { Remove-Item $dst -Recurse -Force -ErrorAction SilentlyContinue }
    Move-Item $src $dst -Force
    Write-Output "renamed"
}
if (Test-Path $dst) {
    Write-Output "--- 顶层 ---"
    Get-ChildItem $dst | ForEach-Object { Write-Output ("  " + $_.Mode + " " + $_.Name) }
    Write-Output "--- app 目录 ---"
    Get-ChildItem (Join-Path $dst "app") -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { Write-Output ("  " + $_.Name) }
    Write-Output "--- 关键文件 ---"
    foreach ($f in @("start.bat","stop.bat","app\index.mjs","node\node.exe","README.md","docs\DEPLOY.md")) {
        $p = Join-Path $dst $f
        if (Test-Path $p) { Write-Output ("  [OK] " + $f) } else { Write-Output ("  [--] " + $f) }
    }
}
