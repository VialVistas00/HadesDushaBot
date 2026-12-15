$ErrorActionPreference = "Continue"
if (Test-Path "C:\qq-bridge") {
    $bak = "C:\qq-bridge.old-" + (Get-Date -Format "yyyyMMdd-HHmmss")
    Move-Item "C:\qq-bridge" $bak -Force
    Write-Output ("moved=" + $bak)
}
& tar -xzf "C:\Users\HPCT\qq-bridge.tar.gz" -C "C:\"
Write-Output "extracted"
if (Test-Path "C:\qq-bridge") {
    Get-ChildItem "C:\qq-bridge" | Select-Object -First 15 | ForEach-Object { Write-Output ("  " + $_.Name) }
    Write-Output "--- 关键文件 ---"
    foreach ($f in @("package.json","src\bridge.js","node_modules","config.example.json")) {
        $p = Join-Path "C:\qq-bridge" $f
        if (Test-Path $p) { Write-Output ("  [OK] " + $f) } else { Write-Output ("  [--] " + $f) }
    }
}
