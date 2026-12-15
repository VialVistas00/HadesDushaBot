$ErrorActionPreference = "Continue"

$p = "C:\qq-bridge\dsh\agent-presets\hades-qa\agent.cordis.yml"
$bak = $p + ".bak-send-" + (Get-Date -Format "yyyyMMdd-HHmmss")
Copy-Item $p $bak -Force
Write-Output ("backup=" + $bak)

$c = Get-Content $p -Raw -Encoding UTF8

# 在【答案要基于资料库】段之前插入发送规则
$anchor = '      【回答必须基于资料库】'
$sendRule = @'
      【必须用工具把话说出去（否则没人看得见）】
      你在 QQ 群里的文字输出**不会自动发到群里**。你必须调用发送工具，否则
      群友什么都看不到 —— 这是本环境最重要的一条。
      
      回答问题时，按这个顺序做：
      1. 先判断（要不要开口）
      2. 调 mcp__hades-kb__hades_recipe 或 hades_search 查资料
      3. **调 mcp__onebot__qq_send_group_message 把答案发出去**
      
      发送工具用法：
      - mcp__onebot__qq_send_group_message
          参数：group_id（群号，从唤醒消息里拿）、message（要发的文字）
      - 也可以用 mcp__onebot__qq_reply（回复某个 message_id）
      
      **只发一次**，不要发两遍。发完就结束这一轮。
      
      如果你发现自己"想了想但没调用发送工具"，那等于什么都没做 —— 
      群友只会觉得你是哑巴。任何要给人看的文字，都必须经过发送工具。

'@

if ($c.Contains($anchor)) {
    $c = $c.Replace($anchor, $sendRule + $anchor)
    [System.IO.File]::WriteAllText($p, $c, [System.Text.UTF8Encoding]::new($false))
    Write-Output "send_rule_inserted"
} else {
    Write-Output "ANCHOR_NOT_FOUND"
}

Write-Output ("new_len=" + (Get-Item $p).Length)
Write-Output ""
Write-Output "=== 确认 ==="
Select-String -Path $p -Pattern "必须用工具把话说出去|qq_send_group_message|qq_reply" | Select-Object -First 5 | ForEach-Object { Write-Output ("  L" + $_.LineNumber + ": " + $_.Line.Trim()) }
