$ErrorActionPreference = "Continue"
$env:HADES_KB_DIR = "D:\hades-kb"
$out = "C:\Users\HPCT\mg3.txt"
$lines = @()
$py = "C:\Users\HPCT\tools\python\python.exe"

# 把 武器形态 加入 MANAGED_KINDS，让 aspects_full 真正覆盖旧条目
$p = "D:\hades-kb\tools\merge_faq.py"
$c = Get-Content $p -Raw -Encoding UTF8
if ($c -notmatch '"武器形态"') {
    $c = $c.Replace('MANAGED_KINDS = {"社区常识", "好感事件", "路线解锁", "系统机制"}', 'MANAGED_KINDS = {"社区常识", "好感事件", "路线解锁", "系统机制", "武器形态", "数值数据"}')
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    $lines += "MANAGED_KINDS updated"
} else {
    $lines += "MANAGED_KINDS already has it"
}

$lines += ((& $py "D:\hades-kb\tools\merge_faq.py" 2>&1) | Select-Object -First 6)
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
