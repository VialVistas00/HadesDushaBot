$ErrorActionPreference = "Stop"
if (Test-Path D:\hades-kb) {
    $bak = "D:\hades-kb.old-" + (Get-Date -Format "yyyyMMdd-HHmmss")
    Move-Item D:\hades-kb $bak -Force
    Write-Output "moved old to $bak"
}
$sw = [Diagnostics.Stopwatch]::StartNew()
& tar -xzf D:\hades-kb.tar.gz -C D:\
$sw.Stop()
Write-Output ("extract_seconds=" + [math]::Round($sw.Elapsed.TotalSeconds,1))
if (Test-Path D:\hades-kb) {
    $f = Get-ChildItem D:\hades-kb -Recurse -File
    $mb = [math]::Round(($f | Measure-Object Length -Sum).Sum / 1MB, 1)
    Write-Output ("files=" + $f.Count + " total_mb=" + $mb)
    Write-Output "top_level:"
    Get-ChildItem D:\hades-kb | ForEach-Object { Write-Output ("  " + $_.Name) }
    foreach ($p in @("index\kb.sqlite","index\recipe_lib.json","index\unlock_graph.json","hades_kb_server.py","tools\hades_kb_mcp.py","tools\recipe_lookup.py")) {
        $full = Join-Path D:\hades-kb $p
        if (Test-Path $full) {
            Write-Output ("  [OK] " + $p + "  " + [math]::Round((Get-Item $full).Length/1KB,1) + " KB")
        } else {
            Write-Output ("  [MISSING] " + $p)
        }
    }
} else {
    Write-Output "EXTRACT_FAILED"
}
