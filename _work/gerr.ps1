$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\gerr.txt"
$lines = @()

$py = "C:\Users\HPCT\tools\python\python.exe"
$r = & $py "D:\hades-kb\tools\gen_recipes.py" 2>&1
$lines += "=== 完整错误 ==="
$lines += ($r | Select-Object -Last 20)

$lines += ""
$lines += "=== unlock_graph.json 是否存在 ==="
$p = "D:\hades-kb\index\unlock_graph.json"
$lines += ("  exists=" + (Test-Path $p))
if (Test-Path $p) {
    $lines += ("  size=" + [math]::Round((Get-Item $p).Length/1KB,1) + "KB")
    $head = Get-Content $p -TotalCount 1 -ErrorAction SilentlyContinue
    $lines += ("  head=" + $head.Substring(0, [Math]::Min(100, $head.Length)))
}

$lines += ""
$lines += "=== gen_recipes.py 里的路径定义 ==="
Select-String -Path "D:\hades-kb\tools\gen_recipes.py" -Pattern "GRAPH\s*=|RAW\s*=|INDEX\s*=|\.parent" | Select-Object -First 10 | ForEach-Object { $lines += ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
