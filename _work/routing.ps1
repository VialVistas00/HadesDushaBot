$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\routing.txt"
$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$c = Get-Content $p -Encoding UTF8

# 找 prefix 开头
$lines = @()
for ($i = 0; $i -lt [Math]::Min(30, $c.Count); $i++) {
    $lines += ("  L" + ($i+1) + ": " + $c[$i])
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
