$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\ma.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"
$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 5)

$t = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
for q in ['这个值怎么算', '倍率怎么算', '宙斯冲刺数值', '为什么数值不一样']:
    r = rl.lookup(q)
    print(('[OK] ' if r else '[MISS] ') + q + ' -> ' + ((rl.format_recipe(r) or '').split(chr(10))[0][:52] if r else ''))
print()
r = rl.lookup('这个值怎么算')
print((rl.format_recipe(r) or '')[:1500])
"@
$t | Set-Content "C:\Users\HPCT\tma.py" -Encoding UTF8
$lines += ""
$lines += (& $py "C:\Users\HPCT\tma.py" 2>&1)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
