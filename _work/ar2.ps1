$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\ar2.txt"
$test = @"
import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r'D:\hades-kb\raw\hades1\Scripts\LootData.lua'
c = open(p, encoding='utf-8', errors='ignore').read()
lines = c.split('\n')

for i, l in enumerate(lines):
    if 'Ariadne' in l:
        print('=== LootData.lua L%d ===' % (i+1))
        for j in range(max(0,i-25), min(i+35, len(lines))):
            print('  %d: %s' % (j+1, lines[j].rstrip()[:140]))
        break
"@
$test | Set-Content "C:\Users\HPCT\ar2.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\ar2.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\ar2.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
