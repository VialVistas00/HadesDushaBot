$ErrorActionPreference = "Continue"
$p = "D:\hades-kb\data\encounters_h2.json"
$j = Get-Content $p -Raw -Encoding UTF8 | ConvertFrom-Json

$extra = @{
    "sys_chaos_encounter" = @("混沌门冷却","混沌门","混沌怎么进","卡俄斯怎么去","混沌祝福怎么拿","混沌门不出现","Chaos门")
    "sys_olympian_spawn" = @("神为什么不刷新","祝福池少了","怎么让神出现")
    "sys_field_npc_cooldown" = @("野外NPC不出","NPC遭遇冷却")
}
foreach ($e in $j.entries) {
    $add = $extra[$e.id]
    if (-not $add) { continue }
    $cur = @($e.aliases)
    foreach ($a in $add) { if ($cur -notcontains $a) { $cur += $a } }
    $e.aliases = $cur
}
[System.IO.File]::WriteAllText($p, ($j | ConvertTo-Json -Depth 20), [System.Text.UTF8Encoding]::new($false))
Write-Output "aliases_added"
