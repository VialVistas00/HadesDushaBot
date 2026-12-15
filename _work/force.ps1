$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\force.txt"
$lines = @()

$p = "C:\qq-bridge\src\bridge.js"
$c = Get-Content $p -Encoding UTF8
$lines += "=== 含 forceLock / HADES_FORCE / atMention 强制的行 ==="
$i = 0
foreach ($l in $c) {
    $i++
    if ($l -match "forceLock|FORCE_AT_MENTION|强制|atMention\s*=\s*true|anyMessage\s*=\s*false") {
        $lines += ("  L" + $i + ": " + $l.TrimEnd().Substring(0, [Math]::Min(150, $l.TrimEnd().Length)))
    }
}

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
