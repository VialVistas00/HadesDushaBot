$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\d6.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

$test = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import importlib, hades_kb_mcp as m
importlib.reload(m)
m._dialogs_cache = None

print('=== 关羽（阿喀琉斯揭示）===')
print(m.tool_dialog({'query':'AchillesRevealsGuanYuAspect01','limit':5}))
print()
print('=== 吉尔伽美什（弥诺陶洛斯揭示）===')
print(m.tool_dialog({'query':'MinotaurRevealsGilgameshAspect01','limit':5}))
"@
$test | Set-Content "C:\Users\HPCT\t6.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\t6.py" 2>&1)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
