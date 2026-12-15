$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\npc.txt"
$test = @"
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r'D:\hades-kb\raw\hades1\Scripts\NPCData.lua'
c = open(p, encoding='utf-8', errors='ignore').read()
lines = c.split('\n')

# 找 AchillesRevealsGuanYuAspect01 定义
for i, l in enumerate(lines):
    if 'AchillesRevealsGuanYuAspect01' in l and '=' in l and 'Required' not in l:
        print('=== NPCData.lua L%d ===' % (i+1))
        for j in range(max(0,i-3), min(i+45, len(lines))):
            print('  %d: %s' % (j+1, lines[j].rstrip()[:130]))
        print()
        break
"@
$test | Set-Content "C:\Users\HPCT\np.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\np.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\npc.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
