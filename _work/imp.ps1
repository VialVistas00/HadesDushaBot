$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\imp.txt"
$lines = @()
$p = "D:\hades-kb\tools\hades_kb_mcp.py"
$c = Get-Content $p -Raw -Encoding UTF8
$lines += "=== 前 40 行的 import ==="
$arr = Get-Content $p -Encoding UTF8
for ($i = 0; $i -lt [Math]::Min(40, $arr.Count); $i++) {
    if ($arr[$i] -match "^import |^from ") { $lines += ("  L" + ($i+1) + ": " + $arr[$i]) }
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
