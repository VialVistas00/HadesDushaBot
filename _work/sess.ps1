$ErrorActionPreference = "Continue"
$sess = "C:\Users\HPCT\.dsh\sessions"
Write-Output ("sessions_dir=" + (Test-Path $sess))
if (Test-Path $sess) {
    $files = Get-ChildItem $sess -Recurse -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 5
    foreach ($f in $files) {
        Write-Output ("  " + $f.Name + "  " + [math]::Round($f.Length/1KB,1) + "KB  " + $f.LastWriteTime.ToString("HH:mm:ss"))
    }
}

Write-Output ""
Write-Output "=== 最新会话里搜 hades 工具 ==="
$latest = Get-ChildItem $sess -Recurse -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($latest) {
    Write-Output ("  file=" + $latest.FullName)
    $c = Get-Content $latest.FullName -Raw -ErrorAction SilentlyContinue
    Write-Output ("  size=" + $c.Length)
    if ($c -match "hades-kb") { Write-Output "  [OK] 会话记录里出现 hades-kb" } else { Write-Output "  [--] 会话记录里无 hades-kb" }
    if ($c -match "hades_recipe") { Write-Output "  [OK] 出现 hades_recipe" } else { Write-Output "  [--] 无 hades_recipe" }
}
