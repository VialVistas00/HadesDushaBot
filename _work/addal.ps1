$ErrorActionPreference = "Continue"
$p = "D:\hades-kb\data\romance_chains.json"
$raw = Get-Content $p -Raw -Encoding UTF8
$j = $raw | ConvertFrom-Json

$extra = @{
    "romance_gift_mechanic" = @("蜜酒最多送几次","蜜酒能送几次","送几次蜜酒","蜜酒上限多少","蜜酒送完怎么办","仙酒怎么用","Ambrosia","送酒给NPC","好感上限")
    "romance_megaera" = @("Be with Megaera","Megaera 攻略","墨盖拉怎么攻略","墨盖拉线")
    "romance_thanatos" = @("Thanatos romance","塔纳托斯线","死神怎么攻略")
    "romance_mutual_exclusion" = @("三人能都攻略吗","好感线能全走完吗","同时攻略三个人")
}

foreach ($e in $j.entries) {
    $add = $extra[$e.id]
    if (-not $add) { continue }
    $cur = @($e.aliases)
    foreach ($a in $add) { if ($cur -notcontains $a) { $cur += $a } }
    $e.aliases = $cur
}

$json = $j | ConvertTo-Json -Depth 20
[System.IO.File]::WriteAllText($p, $json, [System.Text.UTF8Encoding]::new($false))
Write-Output "aliases_updated"
