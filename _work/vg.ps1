$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$test = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
for q in ['关羽形态怎么解锁', '矛4']:
    print('#'*20, q, '#'*20)
    print(rl.format_recipe(rl.lookup(q)))
    print()
"@
$test | Set-Content "C:\Users\HPCT\vg.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\vg.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\vg.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
