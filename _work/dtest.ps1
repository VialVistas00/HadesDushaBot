$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\dtest.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

$lines += "=== 语法检查 ==="
$r = & $py -m py_compile "D:\hades-kb\tools\hades_kb_mcp.py" 2>&1
$lines += ("  exit=" + $LASTEXITCODE)
if ($r) { $lines += ($r | Select-Object -First 5) }

$lines += ""
$lines += "=== 直接测 tool_dialog ==="
$test = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import hades_kb_mcp as m
print('工具列表:', sorted(m.TOOLS.keys()))
print()
print('--- 查 NyxRevealsArthurAspect01 ---')
print(m.tool_dialog({'query': 'NyxRevealsArthurAspect01', 'limit': 4}))
print()
print('--- 查 关羽 ---')
print(m.tool_dialog({'query': 'GuanYu', 'limit': 3}))
"@
$test | Set-Content "C:\Users\HPCT\dt.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\dt.py" 2>&1)

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
