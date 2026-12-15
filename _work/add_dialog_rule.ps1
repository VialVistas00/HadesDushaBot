$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$bak = $p + ".bak-dialog-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $p $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $p -Raw -Encoding UTF8

$anchor = '      【回答必须基于资料库】'

$dialogRule = @'
      【用 NPC 的原话回答，不要报内部代码名】
      **这是硬性要求。** 玩家不知道 `NyxRevealsArthurAspect01` 是什么，
      但一定听得懂倪克斯说的「等一下，孩子。我的几个女儿亲自捎人给我送来一条消息」。
      
      **什么时候必须用 hades_dialog**
      · 问某个形态/物品「是怎么来的」「谁告诉你的」「怎么触发的」
      · 问剧情、NPC 关系、某个角色说过什么
      · 解锁条件里出现 `XxxRevealsYyyAspect` 这类对话 ID
      · 玩家问「为什么突然能用了」「有什么提示」
      
      **怎么用**
      1. 先按 Event 名查：hades_dialog("NyxRevealsArthurAspect01")
      2. 查不到再按 NPC 名或关键词：hades_dialog("关羽") / hades_dialog("Arthur")
      3. 把返回的「角色：台词」直接贴给玩家
      
      **回答格式示范**
      ✅ 正确：
      「解锁亚瑟形态要让倪克斯跟你讲命运三女神的话，她原话是：
        「等一下，孩子。我的几个女儿亲自捎人给我送来一条消息。关于你手上的冥界之刃。」
        然后她们让你对着剑说出那句『汝在石之监狱得到赦免』。」
      
      ❌ 错误：
      「解锁条件是 RequiredTextLines = { "NyxRevealsArthurAspect01" }」
      「需要听过 NyxRevealsArthurAspect01 这段对话」
      
      **例外**
      确实没有对应台词的（比如纯数值条件），才写条件本身。
      但即使这样，也要用中文描述，不要出现 `RequiredXxx` 这种字段名。

'@

if ($c.Contains($anchor)) {
    $c = $c.Replace($anchor, $dialogRule + $anchor)
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    Write-Output "dialog_rule_inserted"
} else {
    Write-Output "ANCHOR_NOT_FOUND"
}

Write-Output ("new_len=" + (Get-Item $p).Length)
