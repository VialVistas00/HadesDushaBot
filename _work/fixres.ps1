$ErrorActionPreference = "Continue"
$out = "C:\Users\HPCT\fixres.txt"
$lines = @()

$p = "D:\hades-kb\data\systems_h2b.json"
$c = Get-Content $p -Raw -Encoding UTF8

# 资源中文名修正
$c = $c.Replace("· ？（MixerOBoss）× 2", "· 金苹果（MixerOBoss）× 2")
$c = $c.Replace("· ？（MixerPBoss）× 2", "· 羽毛（MixerPBoss）× 2")
$c = $c.Replace("泪珠（MixerHBoss）× 2 + ？（MixerPBoss）× 2", "泪珠（MixerHBoss）× 2 + 羽毛（MixerPBoss）× 2")

[System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
$lines += "resources_fixed"

# 顺手修正 routes.json 里的「苔藓」-> 「摩吕草」
$p2 = "D:\hades-kb\data\routes.json"
if (Test-Path $p2) {
    $c2 = Get-Content $p2 -Raw -Encoding UTF8
    $c2 = $c2.Replace("苔藓（PlantFMoly）", "摩吕草（PlantFMoly）")
    [System.IO.File]::WriteAllText($p2, $c2, [System.Text.UTF8Encoding]::new($false))
    $lines += "routes_fixed"
}

# 补别名
$j = Get-Content $p -Raw -Encoding UTF8 | ConvertFrom-Json
$extra = @{
    "sys_boss_difficulty_pact" = @("敌手之誓怎么开","难度怎么变高","boss太弱","想让boss强点","敌手祭坛","敌手效果")
    "sys_hammer_loot" = @("锤子不出了","怎么没有锤子","Daedalus","锤子强化","武器改造")
    "sys_talent_drop" = @("天赋不出","怎么拿天赋","Talent")
    "sys_spell_drop" = @("法术不出","塞勒涅不出来","月亮祝福","月相")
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
$lines += "aliases_added"

[System.IO.File]::WriteAllLines($out, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Output "done"
