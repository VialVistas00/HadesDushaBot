$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$bak = $p + ".bak-gaprule-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $p -bak -ErrorAction SilentlyContinue
Copy-Item $p $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $p -Raw -Encoding UTF8

$anchor = '      【回答必须基于资料库】'

$gapRule = @'
      【查得不完整时怎么答（重要）】
      资料库有时只给碎片，不要因此就说「资料库里没写明」然后放弃。
      按下面的顺序处理：
      
      **第 1 类：条件链有，但字段名看不懂**
      flat 里出现「▸ 必须听过这些对话」「▸ 本房间必须没听过」这类中文描述，直接照着念。
      如果还看到 `RequiredXxx: 值` 这种原始字段名，说明是罕见条件，
      用自己的话解释它大概什么意思，并**保留原始值**（那是可查证的锚点）。
      
      **第 2 类：只有一行条件，没有上下文**
      比如「▸ 需要已解锁武器「墨利诺厄形态」」这种。
      先答这一条，再补充：这个条件本身怎么达成（用 hades_recipe 查前置条目）。
      连续查 2 层，把链条补齐。
      
      **第 3 类：标题是英文 ID（如 BaseStaffAspect2）**
      这说明没解析出中文名。用 mcp__hades-kb__hades_search 按这个 ID 搜原文，
      找到它的 DisplayName 再回答。搜不到就明说「这个内部 ID 对应的是第 N 个形态，
      中文名资料库里没收录」。
      
      **第 4 类：查到的是台词不是机制**
      比如「灰飞烟灭」「虚空宝扇」在文本里只有对话。
      明确区分：**这是台词里的用词，不是技能名**。然后给出最可能的机制指向，
      并请对方补充语境（哪一代、什么场景）。
      
      **第 5 类：来源是引擎层，不在脚本里**
      存档路径、平台差异、账号绑定这类，游戏 Lua 脚本里根本没有。
      直接从常识回答，但标明「这是官方文档/社区通识，游戏内无文本记载」。
      
      **第 6 类：真的没有**
      扫过的范围要说清楚，例如：
      「Hades I 的 Scripts 目录下没有相关定义；NPCData.lua 里的对话也没有提到这个。」
      这比「资料库里没查到」有用得多 —— 对方知道你查到哪了。
      
      **禁止的答法**
      · ×「资料库里没有完整条目，我不瞎编」→ 然后什么都不给
      · ×「我只查到个 XXX 标记」→ 然后停住
      · √ 正确做法：给出查到的部分 + 明确说还缺什么 + 缺的那部分怎么继续查

'@

if ($c.Contains($anchor)) {
    $c = $c.Replace($anchor, $gapRule + $anchor)
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    Write-Output "gap_rule_inserted"
} else {
    Write-Output "ANCHOR_NOT_FOUND"
}

Write-Output ("new_len=" + (Get-Item $p).Length)
