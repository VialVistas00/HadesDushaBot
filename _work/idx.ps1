$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\idx.txt"
$lines = @()
$lines += "=== gen_recipes.py L1-30 ==="
$c = Get-Content "D:\hades-kb\tools\gen_recipes.py" -Encoding UTF8
for ($i = 0; $i -lt [Math]::Min(30, $c.Count); $i++) { $lines += ("  " + ($i+1) + ": " + $c[$i]) }
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
