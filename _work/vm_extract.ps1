$ErrorActionPreference = 'Stop'
Write-Output "=== 解压到 D:\hades-kb ==="
$target = 'D:\'
$archive = 'D:\hades-kb.tar.gz'

if (Test-Path 'D:\hades-kb') {
    Write-Output "  已存在，先备份"
    Move-Item 'D:\hades-kb' "D:\hades-kb.old-$(Get-Date -Format 'yyyyMMdd-HHmmss')" -Force
}

# Windows 10+ 自带 tar（bsdtar），支持 .tar.gz
$sw = [Diagnostics.Stopwatch]::StartNew()
& tar -xzf $archive -C $target
$sw.Stop()
Write-Output "  解压耗时: $([math]::Round($sw.Elapsed.TotalSeconds,1)) 秒"

Write-Output ""
Write-Output "=== 结果 ==="
if (Test-Path 'D:\hades-kb') {
    $files = Get-ChildItem 'D:\hades-kb' -Recurse -File
    $mb = [math]::Round(($files | Measure-Object Length -Sum).Sum / 1MB, 1)
    Write-Output "  文件数: $($files.Count)"
    Write-Output "  总大小: $mb MB"
    Write-Output ""
    Write-Output "  顶层结构:"
    Get-ChildItem 'D:\hades-kb' | ForEach-Object { Write-Output "    $($_.Name)" }
    Write-Output ""
    Write-Output "  关键文件:"
    foreach ($f in @('index\kb.sqlite','index\recipe_lib.json','index\unlock_graph.json','hades_kb_server.py','tools\hades_kb_mcp.py')) {
        $p = Join-Path 'D:\hades-kb' $f
        if (Test-Path $p) {
            $size = [math]::Round((Get-Item $p).Length / 1KB, 1)
            Write-Output "    [OK] $f  ($size KB)"
        } else {
            Write-Output "    [缺失] $f"
        }
    }
} else {
    Write-Output "  [FAIL] 解压后目录不存在"
}
Write-Output "DONE"
