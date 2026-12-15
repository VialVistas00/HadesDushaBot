$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\persona_check.txt"
$lines = @()

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$c = Get-Content $p -Encoding UTF8

$lines += "=== 提到 hades_recipe 的行 ==="
$i = 0
foreach ($l in $c) {
    $i++
    if ($l -match "hades_recipe|hades_dialog") {
        $lines += ("  L" + $i + ": " + $l.Trim())
    }
}

$lines += ""
$lines += "=== 工具分工段落 ==="
$inblock = $false
$i = 0
foreach ($l in $c) {
    $i++
    if ($l -match "工具分工") { $inblock = $true }
    if ($inblock) {
        $lines += ("  L" + $i + ": " + $l.Trim())
        if ($l -match "^\s*【" -and $l -notmatch "工具分工" -and $i -gt 5) { $inblock = $false }
    }
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
