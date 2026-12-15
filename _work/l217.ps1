$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\l217.txt"
$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$c = Get-Content $p -Encoding UTF8
$lines = @()
for ($i = 205; $i -lt [Math]::Min(225, $c.Count); $i++) {
    $lines += ("  L" + ($i+1) + ": [" + $c[$i] + "]")
}
[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
