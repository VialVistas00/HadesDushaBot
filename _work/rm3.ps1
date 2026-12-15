$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\rm3.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"
$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 5)

$t = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
for q in ['稀有度加多少', '稀有度倍率', '提一档加多少', '稀有度描述', '五档稀有度']:
    r = rl.lookup(q)
    print(('[OK] ' if r else '[MISS] ') + q + ' -> ' + ((rl.format_recipe(r) or '').split(chr(10))[0][:50] if r else ''))
"@
$t | Set-Content "C:\Users\HPCT\trm.py" -Encoding UTF8
$lines += ""
$lines += (& $py "C:\Users\HPCT\trm.py" 2>&1)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
