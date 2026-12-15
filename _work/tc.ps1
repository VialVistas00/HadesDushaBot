$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\tools_chk.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

$t = @"
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\hades-kb\tools')
import hades_kb_mcp as m
for name, spec in m.TOOLS.items():
    print('=' * 55)
    print(name)
    d = spec['schema'].get('description', '')
    print('  说明:', d[:200])
    props = spec['schema'].get('inputSchema', {}).get('properties', {})
    print('  参数:', list(props.keys()))
"@
$t | Set-Content "C:\Users\HPCT\tc.py" -Encoding UTF8
$lines += (& $py "C:\Users\HPCT\tc.py" 2>&1)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
