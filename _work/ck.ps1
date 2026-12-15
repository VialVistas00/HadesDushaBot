$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$test = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
r = rl.lookup('关羽形态怎么解锁')
print('=== format_recipe 完整输出 ===')
print(rl.format_recipe(r))
print()
print('=== 条目里有没有 description ===')
print('has description:', bool(r.get('description')))
print('description 长度:', len(r.get('description') or ''))
"@
$test | Set-Content "C:\Users\HPCT\ck.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\ck.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\ck.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
