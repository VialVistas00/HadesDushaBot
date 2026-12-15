$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$test = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import recipe_lookup as rl
import hades_kb_mcp as m
m._dialogs_cache = None

# 1) 配方输出
print('########## hades_recipe 输出 ##########')
print(rl.format_recipe(rl.lookup('关羽形态怎么解锁')))
print()
print('########## hades_dialog 输出 ##########')
print(m.tool_dialog({'query':'AchillesRevealsGuanYuAspect01','limit':5}))
"@
$test | Set-Content "C:\Users\HPCT\full.py" -Encoding UTF8
$r = & "C:\Users\HPCT\tools\python\python.exe" "C:\Users\HPCT\full.py" 2>&1
[System.IO.File]::WriteAllLines("C:\Users\HPCT\full.txt", $r, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
