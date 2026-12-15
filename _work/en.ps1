$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\en.txt"
$test = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
print(rl.format_recipe(rl.lookup('关羽形态怎么解锁')))
"@
$test | Set-Content "C:\Users\HPCT\en.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\en.py" 2>&1
[System.IO.File]::WriteAllLines($out, $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
