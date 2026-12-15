$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\trigger.txt"
$lines = @()

$py = "C:\Users\HPCT\tools\python\python.exe"
$test = @"
import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r'D:\hades-kb\raw\hades1\Scripts\WeaponUpgradeData.lua'
c = open(p, encoding='utf-8', errors='ignore').read()
lines = c.split('\n')

# 找 SpearSpinTravel 定义
for i, l in enumerate(lines):
    if 'SpearSpinTravel' in l:
        print('=== WeaponUpgradeData.lua L%d ===' % (i+1))
        for j in range(max(0,i-6), min(i+30, len(lines))):
            print('  %d: %s' % (j+1, lines[j].rstrip()[:140]))
        break
"@
$test | Set-Content "C:\Users\HPCT\tg.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\tg.py" 2>&1)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
