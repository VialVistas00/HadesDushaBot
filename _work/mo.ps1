$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\mcpout.txt"
$lines = @()

$env:HADES_KB_DIR = "D:\hades-kb"
$py = "C:\Users\HPCT\tools\python\python.exe"
$mcp = "D:\hades-kb\tools\recipe_lookup.py"

foreach ($q in @("盾4", "hades存档文件在哪里", "虚空宝扇是什么")) {
    $lines += "=== $q ==="
    $r = & $py $mcp $q 2>&1
    $lines += ($r | Select-Object -First 12)
    $lines += ""
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
