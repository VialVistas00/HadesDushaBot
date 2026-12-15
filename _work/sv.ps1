$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\sv.txt"
$lines = @()

$sv = Get-Content "C:\qq-bridge\state\social-v2.json" -Raw -Encoding UTF8 -ErrorAction SilentlyContinue
$j = $sv | ConvertFrom-Json

$lines += "=== paused ==="
$lines += ("  " + ($j.paused | ConvertTo-Json -Compress -Depth 5))

$lines += ""
$lines += "=== conversations 里的键 ==="
if ($j.conversations) {
    $j.conversations.PSObject.Properties | ForEach-Object {
        $lines += ("  " + $_.Name)
        $node = $_.Value
        $lines += ("    triggers = " + ($node.triggers | ConvertTo-Json -Compress))
        $lines += ("    mode = " + $node.mode + "  infinite = " + $node.infinite)
        $lines += ("    agentToken_len = " + $(if($node.agentToken){$node.agentToken.Length}else{0}))
        $lines += ("    noActionCount = " + $node.noActionCount)
    }
}

Set-Content -Path $out -Value $lines -Encoding UTF8
Write-Output "done"
