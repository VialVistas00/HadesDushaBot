$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\provfull.txt"
$lines = @()

$patch = "C:\Users\HPCT\.dsh\profiles\web\cordis.patch.yml"
$all = Get-Content $patch -Encoding UTF8

$lines += "=== llm 配置段 L25-95 ==="
for ($i = 24; $i -lt [Math]::Min(96, $all.Count); $i++) {
    $lines += ("  " + ($i+1) + ": " + $all[$i])
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
